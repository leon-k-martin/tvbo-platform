# -*- coding: utf-8 -*-
"""One-flow ingestion: tvbo ground-truth YAML -> validated -> Odoo records.

Run as the module's ``post_init_hook``. There is a single path from the canonical
data to the platform database:

    tvbo/explore/database/<category>/*.yaml
        -> tvbo.explore.database (enumerate/resolve)
        -> tvbo.specify.sources.yaml_loader (validate against tvbo's Pydantic models)
        -> recursive Odoo create()

It runs on every deploy: a record whose ground truth changed is replaced under its id, and one that tvbo no longer has is deleted (:func:`seed_database`).

Because the Odoo models are generated from the same LinkML schema (alias-aware), the validated pydantic field names line up 1:1 with the Odoo fields — the only remapping needed is the generator's ``RENAMED_SLOTS`` for slots named after Odoo's record API (e.g. id->record_id, env->record_env). Enums are seeded from the generated pydantic Enum classes so the values stored in lookup models are exactly the values the data uses.
"""
import collections
import enum as _enum
import functools
import hashlib
import importlib.util
import json
import logging
import math
import re

from odoo import SUPERUSER_ID, models
from odoo.tools import SQL

from tvbo_ui import bibliography

from . import schema_models
from .schema_models import RENAMED_SLOTS

SCHEMA_MODELS = frozenset(cls._name for cls in vars(schema_models).values() if isinstance(cls, type) and issubclass(cls, models.BaseModel))
"""The models generated from the LinkML schema, the only ones the public sudo routes may touch."""

_logger = logging.getLogger(__name__)

_INGEST_MODULE = "__tvbo_ingest__"
"""Synthetic module namespace for the external IDs that make ingestion idempotent. Each ingested ground-truth record gets an ir.model.data row keyed by its category and its :func:`_entries` key here, so a re-run finds what already exists, the field-agnostic equivalent of Odoo's own data-file idempotency. It is not a real addon, so it never enters the module graph and `-u tvbo`'s orphan cleanup never prunes these rows."""


_STORED = "tvbo.ground_truth"
"""The setting that tells the next seed what this one stored: under ``digests`` the digest of the ground truth of each curated record by its external-id name, and under ``former`` the rows of replaced or dropped records that a record still links, as ``[model, id]``."""


def _xmlid(category, name):
    """Deterministic, collision-free external-id name for a (category, entry)."""
    return re.sub(r"[^a-z0-9_]+", "_", f"{category}_{name}".lower()).strip("_")

# Registry path fragments to skip. Empty: the neuroml/ folder (raw NeuroML→LEMS
# import staging — the "… as LEMS" experiments and exotic dynamics) is now
# ingested too, so the KG matches the full tvbo-api ground truth. Re-add
# "/neuroml/" here to curate it back out.
_EXCLUDE_PATH_PARTS = ()


def _entries(registry, category):
    """Every ground-truth file of *category* as ``(key, path)``. The key is the record's name, or its file stem when several files share that name (twenty atlases are all ``Schaefer2018``), so it names exactly one file."""
    files = [(e["name"], e["path"]) for e in registry.list_entries_with_metadata(category)
             if not any(part in str(e["path"]) for part in _EXCLUDE_PATH_PARTS)]
    shared = collections.Counter(name for name, _ in files)
    return [(name if shared[name] == 1 else path.stem, path) for name, path in files]


@functools.cache
def record_iris():
    """Each ingested record's external-id name mapped to its TVB-O IRI path (``models/JansenRit``), the page ``https://w3id.org/tvbo/<path>`` resolves to, built once per process from tvbo's own ``registry.record_iri``; the ground truth does not change while the server runs."""
    from tvbo.explore import database as registry
    return {_xmlid(category, key): registry.record_iri(registry.database_dir(category).name, path).removeprefix("tvbo:")
            for _, category in _INGEST for key, path in _entries(registry, category)}


def markers(env, model_name, record_ids):
    """The markers of those of *record_ids* (of *model_name*) that were ingested from the ground truth."""
    return env["ir.model.data"].sudo().search([("module", "=", _INGEST_MODULE), ("model", "=", model_name), ("res_id", "in", list(record_ids))])


def record_page(env, model_name, record_ids):
    """Each of *record_ids* (of *model_name*) that was ingested from the ground truth, mapped to its TVB-O IRI path; records made on the platform have none."""
    found = markers(env, model_name, record_ids)
    iris = record_iris() if found else {}
    return {marker.res_id: iris[marker.name] for marker in found if marker.name in iris}


def record_at(env, path):
    """The platform record ingested for the TVB-O IRI path *path*, or ``None`` when no ingested record has that IRI."""
    xmlid = next((name for name, iri in record_iris().items() if iri.casefold() == path.casefold()), None)
    return env.ref(f"{_INGEST_MODULE}.{xmlid}", raise_if_not_found=False) if xmlid else None

# (pydantic class, registry category) for the building blocks to ingest.
# ``Study`` (bibliographic sources) is seeded from the studies/ directory; the
# files are BibTeX-style records (a Study), not SimulationStudy experiment
# containers — full bibliographic detail stays in references.bib (citekey join).
# ``SimulationTool`` is the software/ directory (neurolib, Brian2, Arbor, …) ->
# tvbo.simulation_tool; requires the "SimulationTool": "software" registry entry.
_INGEST = [
    ("Dynamics", "Dynamics"),
    ("Coupling", "Coupling"),
    ("Integrator", "Integrator"),
    ("GraphGenerator", "GraphGenerator"),
    ("BrainAtlas", "BrainAtlas"),
    ("Network", "Network"),
    ("Observation", "Observation"),
    ("Continuation", "Continuation"),
    ("Study", "Study"),
    ("SimulationExperiment", "SimulationExperiment"),
    ("SimulationTool", "SimulationTool"),
    ("Function", "Function"),
    ("Theme", "Theme"),  # themes/ also lists its files as Palette; one entry ingests them once
]

# Best-effort audit trail to a file in the data volume, because addon logging
# during post_init_hook is not reliably surfaced in the install logs.
_AUDIT_PATH = "/var/lib/odoo/tvbo_ingest.log"


def _audit(msg):
    _logger.info("tvbo ingest: %s", msg)
    try:
        with open(_AUDIT_PATH, "a") as fh:
            fh.write(str(msg) + "\n")
    except Exception:  # noqa: BLE001
        pass


def _camel_to_snake(name):
    import re
    s1 = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s1).lower()


def _to_text(value):
    if isinstance(value, (list, tuple)):
        return "\n".join(str(v) for v in value)
    return value if isinstance(value, str) else str(value)


def _json_safe(value):
    """Make a value safe for a Postgres json/jsonb column.

    Non-finite floats (inf/-inf/nan) are valid Python-JSON but Postgres rejects
    them ('invalid input syntax for type json — Token "Infinity" is invalid'),
    which aborts the INSERT. Because the per-field handler keeps issuing SQL on
    the now-aborted cursor, the failure cascades (InFailedSqlTransaction) across
    the rest of the record and the WHOLE record is lost (e.g. dynamics with an
    unbounded range hi=inf: KIonEx, CoombesByrne, …). Represent the non-finite
    values as string tokens so the record still ingests and the bound round-trips
    (YAML .inf <-> "Infinity")."""
    if isinstance(value, float):
        if math.isinf(value):
            return "Infinity" if value > 0 else "-Infinity"
        if math.isnan(value):
            return "NaN"
        return value
    if isinstance(value, dict):
        return {k: _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    return value


def unset_fields(record):
    """The stored number, flag and JSON fields of *record* that hold no value. Odoo reads such a field as 0 or ``False``, which tvbo would take for something someone gave."""
    names = [name for name, field in record._fields.items() if field.type in ("integer", "float", "boolean", "json") and field.store]
    record.flush_recordset(names)
    record.env.cr.execute(SQL("SELECT %s FROM %s WHERE id = %s", SQL(", ").join(map(SQL.identifier, names)), SQL.identifier(record._table), record.id))
    return [name for name, value in zip(names, record.env.cr.fetchone()) if value is None]


def store_as_given(record, values):
    """Write *values*, by field name, past Odoo, which stores a missing number as 0 and a JSON zero as nothing."""
    if values:
        record.flush_recordset(list(values))
        record.env.cr.execute(SQL("UPDATE %s SET %s WHERE id = %s", SQL.identifier(record._table), SQL(", ").join(SQL("%s = %s", SQL.identifier(name), value) for name, value in values.items()), record.id))
        record.invalidate_recordset(list(values))


def _json_zeros(record, values):
    """Those of *values*, by field name, that are a zero for a JSON field of *record*, as the text the database reads."""
    return {name: json.dumps(value) for name, value in values.items() if record._fields[name].type == "json" and isinstance(value, (int, float)) and not value}


def take_over(target, source):
    """Make *target* hold what *source*, a record of the same model, holds, and nothing else. A number *source* was not given stays not given, and a JSON zero stays a zero."""
    fields = {name: field for name, field in target._fields.items() if field.store and not field.compute and name not in models.MAGIC_COLUMNS}
    values = {name: field.convert_to_write(source[name], source) for name, field in fields.items()}
    unset = dict.fromkeys(unset_fields(source))
    target.write(values)
    store_as_given(target, {name: value for name, value in _json_zeros(target, values).items() if name not in unset} | unset)


FORMER = "former"
"""The key of a `_create_record` cache with the ids, by model name, of the rows a name must not link: those of records being replaced."""
OWN, AWAITED = "own", "awaited"
"""The keys of a `_create_record` cache with the ``(model, name)`` of what the record itself defines, which a name in it means before anything else, and of those a name was read for before their definition: their row holds only the name until then."""
MADE = "made"
"""The key of a `_create_record` cache under which a caller that sets it to a list gets every record made."""


def _made(cache, record):
    """*record*, just created, after noting it for a caller that asked (``MADE``)."""
    if MADE in cache:
        cache[MADE].append(record)
    return record


def _linkable(env, comodel):
    """Domain on *comodel* for the rows a name in a record may link: for the seed the rows the seed made, for a user's push ``ModelShare.linkable_domain``."""
    if env.uid == SUPERUSER_ID:
        return [("create_uid", "=", SUPERUSER_ID)]
    return env["tvbo.model_share"].linkable_domain(comodel)


def _resolve_one(env, comodel, value, cache):
    """Resolve a single related value to a record id."""
    if comodel not in env:
        return None
    Model = env[comodel].sudo()
    if isinstance(value, dict):
        try:
            return _create_record(env, comodel, value, cache)
        except Exception as exc:  # noqa: BLE001
            _logger.warning("tvbo ingest: nested %s create failed: %s", comodel, exc)
            return None
    if isinstance(value, (str, int, float, bool)):
        # Enum / name reference: match an existing lookup record.
        key = str(value)
        cache_key = (comodel, key)
        if cache_key in cache:
            return cache[cache_key]
        named = ["|", ("name", "=", key), ("technical_name", "=", key)] if "technical_name" in Model._fields else [("name", "=", key)]
        own = cache_key in cache[OWN]
        rec = Model if own else Model.search([*named, *_linkable(env, comodel), ("id", "not in", cache.get(FORMER, {}).get(comodel, []))], limit=1)
        if not rec and "name" in Model._fields:
            rec = _made(cache, Model.create({"name": key}))
            if own:
                cache[AWAITED].add(cache_key)
        rid = rec.id if rec else None
        cache[cache_key] = rid
        return rid
    return None


def _items(value):
    """The members of a schema collection, which the data gives either as a list or as a dict keyed by each member's identifier."""
    if isinstance(value, dict):
        return list(value.values())
    if isinstance(value, (list, tuple)):
        return list(value)
    return []


def _resolve_many(env, comodel, value, cache):
    ids = []
    for item in _items(value):
        rid = _resolve_one(env, comodel, item, cache)
        if rid:
            ids.append(rid)
    return ids


def _natural_key(Model, data):
    """Return ``(odoo_field, value)`` identifying this record for idempotency, or ``(None, None)``. Prefers the schema id (stored under its ``RENAMED_SLOTS`` field), then name, then label — whichever the model actually has and the data provides. It finds a row an older seed made without a marker."""
    for schema_key in ("id", "name", "label"):
        odoo_field = RENAMED_SLOTS.get(schema_key, schema_key)
        if odoo_field in Model._fields and data.get(schema_key) not in (None, ""):
            return odoo_field, data[schema_key]
    return None, None


def _unmarked_row(env, Model, data, former=()):
    """The row the seed made for *data* without a marker, to adopt instead of making a twin: one from before markers existed, or one that holds nothing but the name another record gave. None unless exactly one unmarked row made by the superuser, outside *former*, has its natural key: keys repeat (twenty atlases are named Schaefer2018), a row a user made stays theirs, and one with content that a record links is a part of that record."""
    field, value = _natural_key(Model, data)
    if not field:
        return None
    prior = Model.search([(field, "=", value), ("create_uid", "=", SUPERUSER_ID)]).filtered(lambda row: (row._name, row.id) not in former)
    if len(prior) != 1 or markers(env, Model._name, prior.ids):
        return None
    holds_more = any(prior[name] for name, held in prior._fields.items() if held.store and name != field and name not in models.MAGIC_COLUMNS)
    return None if holds_more and _linked(env, prior._name, prior.ids) else prior


def _defined(env, model_name, data):
    """The ``(model, name)`` of every named record that *data*, a schema-shaped dict of *model_name*, holds within it."""
    for key, value in data.items():
        field = env[model_name]._fields.get(RENAMED_SLOTS.get(key, key))
        if field and field.relational:
            for item in [value] if field.type == "many2one" else _items(value):
                if isinstance(item, dict):
                    yield field.comodel_name, item.get("name")
                    yield from _defined(env, field.comodel_name, item)


def _create_record(env, model_name, data, cache):
    """Create an Odoo record from a schema-shaped dict, with the records it holds, and return its id. *cache* serves one record: it is empty, or tells what to collect (``MADE``) and what to avoid (``FORMER``)."""
    if model_name not in env:
        return None
    if OWN not in cache:
        cache.update({OWN: set(_defined(env, model_name, data)), AWAITED: set()})
    Model = env[model_name].sudo()
    fields = Model._fields
    vals = {}
    for key, value in data.items():
        if value is None:
            continue
        fname = RENAMED_SLOTS.get(key, key)
        f = fields.get(fname)
        if f is None:
            continue  # field not on this model (e.g. schema extra) -> skip
        t = f.type
        try:
            if t in ("char", "text", "html"):
                vals[fname] = _to_text(value)
            elif t == "integer":
                vals[fname] = int(value)
            elif t == "float":
                vals[fname] = float(value)
            elif t == "boolean":
                vals[fname] = bool(value)
            elif t in ("date", "datetime"):
                vals[fname] = value
            elif t == "selection":
                vals[fname] = value if isinstance(value, str) else str(value)
            elif t == "json":
                vals[fname] = _json_safe(value)
            elif t in ("many2one", "many2many"):
                # A linked record the database refuses costs this one field, not the transaction.
                with env.cr.savepoint():
                    if t == "many2one":
                        if rid := _resolve_one(env, f.comodel_name, value, cache):
                            vals[fname] = rid
                    elif ids := _resolve_many(env, f.comodel_name, value, cache):
                        vals[fname] = [(6, 0, ids)]
        except Exception as exc:  # noqa: BLE001
            vals.pop(fname, None)
            _logger.warning("tvbo ingest: %s.%s skipped (%s)", model_name, fname, exc)
    record = _made(cache, Model.create(vals))
    store_as_given(record, _json_zeros(record, vals))
    key = (model_name, data.get("name"))
    if key in cache[AWAITED]:
        cache[AWAITED].remove(key)
        awaiting = Model.browse(cache[key])
        take_over(awaiting, record)
        if MADE in cache:
            cache[MADE].remove(record)
        record.unlink()
        return awaiting.id
    if key in cache[OWN]:
        cache.setdefault(key, record.id)
    return record.id


def _seed_enums(env, datamodel):
    """Seed each enum lookup model from its generated pydantic Enum class."""
    seeded = 0
    for attr in dir(datamodel):
        obj = getattr(datamodel, attr)
        if not (isinstance(obj, type) and issubclass(obj, _enum.Enum) and obj is not _enum.Enum):
            continue
        model_name = "tvbo." + _camel_to_snake(obj.__name__)
        if model_name not in env:
            continue
        Model = env[model_name].sudo()
        for member in obj:
            value = str(member.value)
            try:
                with env.cr.savepoint():
                    if Model.search([("name", "=", value)], limit=1):
                        continue
                    Model.create({
                        "name": value,
                        "technical_name": member.name,
                        "description": (member.__doc__ or "")[:500],
                    })
                seeded += 1
            except Exception as exc:  # noqa: BLE001
                _audit(f"enum {model_name}.{value} FAILED: {exc}")
    _logger.info("tvbo ingest: seeded %d enum values", seeded)


def _ground_truth(path, pyd_cls_name):
    """The ground-truth file at *path* as a plain dict, loaded strictly by tvbo itself: schema and data ship in the same tvbo release, so a field the schema lacks is a tvbo bug, which fails that record into the audit log (and ``scripts/schema_drift.py`` names it)."""
    from tvbo.specify.datamodel import pydantic as datamodel
    from tvbo.specify.sources import yaml_loader
    return yaml_loader.load(path, getattr(datamodel, pyd_cls_name)).model_dump(mode="python", by_alias=True, exclude_none=True)


def study_details(citekey):
    """The bibliography's details of a study as its record stores them: the authors one per line, as every text of several values."""
    return {name: "\n".join(value) if isinstance(value, list) else value for name, value in bibliography.study(citekey).items()}


def _refill_study_details(env):
    """Write each study's schema fields (title, authors, year, doi, type) from references.bib by its citekey, which is all a study's file holds: a curated study takes every value the bib gives, so a corrected bib reaches it, while a study someone saved keeps its own values and only fills the empty ones."""
    saved, updated = env["tvbo.model_share"].saved_ids("tvbo.study"), 0
    for study in env["tvbo.study"].sudo().search([("citekey", "!=", False)]):
        vals = {name: value for name, value in study_details(study.citekey).items() if name in study._fields and study[name] != value and (study.id not in saved or not study[name])}
        if vals:
            study.write(vals)
            updated += 1
    _audit(f"studies: {updated} updated from references.bib")


def _close_backend(env):
    """Drop every access right on a schema model that is not the administrators': the ones an older addon gave staff and reviewers stay in the database when an upgrade fails or is skipped, and would let them read every draft."""
    env["ir.model.access"].sudo().search([("model_id.model", "in", list(SCHEMA_MODELS)), ("group_id", "!=", env.ref("base.group_system").id)]).unlink()


def _parts(records, kept):
    """The rows of the schema's models that *records*, made by the seed, reach through their links and that the seed made for them, as ``(model, id)``. Left out are *kept*, the rows with an external id, and the lookup rows of enums, which stand for themselves."""
    reached, level = set(), [records]
    while level:
        linked = [row[name] for rows in level for row in rows for name, field in row._fields.items() if field.store and field.relational and field.comodel_name in SCHEMA_MODELS]
        level = []
        for rows in linked:
            if "technical_name" not in rows._fields:
                rows = rows.filtered(lambda row: (row._name, row.id) not in reached and (row._name, row.id) not in kept and row.create_uid.id == SUPERUSER_ID)
                reached.update((row._name, row.id) for row in rows)
                level.append(rows)
    return reached


def _linked(env, model_name, ids):
    """Those of *ids*, of *model_name*, that a stored link of any record names."""
    found = set()
    for model in env.registry.values():
        for field in model._fields.values() if model._auto and not model._abstract else ():
            if field.store and field.relational and field.comodel_name == model_name:
                table, column = (field.relation, field.column2) if field.type == "many2many" else (model._table, field.name)
                env.cr.execute(SQL("SELECT DISTINCT %s FROM %s WHERE %s = ANY(%s)", SQL.identifier(column), SQL.identifier(table), SQL.identifier(column), list(ids)))
                found.update(row[0] for row in env.cr.fetchall())
    return found


def _by_model(rows):
    """The ids of *rows*, ``(model, id)``, by model name."""
    ids = collections.defaultdict(set)
    for model_name, row_id in rows:
        ids[model_name].add(row_id)
    return ids


def _delete_unlinked(env, rows):
    """Delete those of *rows*, ``(model, id)``, that no record links, again until each one left is linked, and return the ones left. A row a user's record links stays."""
    left, deleted = {model_name: ids for model_name, ids in _by_model(rows).items() if model_name in env}, True
    while deleted:
        deleted = False
        for model_name, ids in left.items():
            env.flush_all()
            if unlinked := ids - _linked(env, model_name, ids):
                env[model_name].sudo().browse(unlinked).exists().unlink()
                ids -= unlinked
                deleted = True
    return {(model_name, row_id) for model_name, ids in left.items() for row_id in ids}


def _readdress_code(env):
    """Give each function or class of tvbo that a record names by a module tvbo no longer has the one module under which the curated records name it, so that what a user saved before a release moved it can still be written as code."""
    @functools.cache
    def found(module):
        try:
            return importlib.util.find_spec(module) is not None
        except ImportError:
            return False

    for model_name in ("tvbo.callable", "tvbo.class_reference"):
        rows = env[model_name].sudo().search([("module", "=like", "tvbo.%")])
        lost = rows.filtered(lambda row: not found(row.module))
        modules = collections.defaultdict(set)
        for row in (rows - lost).filtered(lambda row: row.create_uid.id == SUPERUSER_ID):
            modules[row.name].add(row.module)
        for row in lost.filtered(lambda row: len(modules[row.name]) == 1):
            [row.module] = modules[row.name]


def _digest(value):
    return hashlib.sha256(json.dumps(value, default=str).encode()).hexdigest()


def _seed_records(env, registry):
    """Make each curated record that is missing, replace under its id each one whose ground truth or whose schema is not what the last seed stored, and delete those tvbo no longer has, with the parts nothing links any more. What changed is collected before anything is made, so that a name in a new record cannot link a part of a replaced one."""
    settings, IMD = env["ir.config_parameter"].sudo(), env["ir.model.data"].sudo()
    stored = json.loads(settings.get_param(_STORED, "{}"))
    digests, former = stored.get("digests", {}), {tuple(row) for row in stored.get("former", [])}
    schema = _digest([(name, field.name, field.type, field.comodel_name) for name in sorted(SCHEMA_MODELS) for field in env[name]._fields.values()])
    kept = {(marker.model, marker.res_id) for marker in IMD.search([("model", "in", list(SCHEMA_MODELS))])}
    changed, counts = [], collections.Counter()
    for cls, category in _INGEST:
        model_name = "tvbo." + _camel_to_snake(cls)
        try:
            Model, entries = env[model_name].sudo(), _entries(registry, category)
        except Exception as exc:  # noqa: BLE001
            _audit(f"cannot list {category}: {exc}")
            continue
        marked = {marker.name: marker for marker in IMD.search([("module", "=", _INGEST_MODULE), ("model", "=", model_name)])}
        for name, path in entries:
            xmlid = _xmlid(category, name)
            marker = marked.pop(xmlid, IMD)
            row = Model.browse(marker.res_id).exists()
            if marker and not row:  # deleted past the ORM, which would have deleted the marker too
                marker.unlink()
            try:
                digest = _digest([schema, _ground_truth(str(path), cls)])
            except Exception as exc:  # noqa: BLE001
                digests.pop(xmlid, None)
                _audit(f"{category}/{name} FAILED: {type(exc).__name__}: {exc}")
                continue
            if not row or digests.get(xmlid) != digest:
                former |= _parts(row, kept)
                changed.append((cls, name, path, xmlid, row, digest))
        for marker in marked.values() if entries else ():
            former |= {(model_name, marker.res_id), *_parts(Model.browse(marker.res_id).exists(), kept)}
            digests.pop(marker.name, None)
            _audit(f"{category}/{marker.name}: no longer in tvbo, deleted unless a record links it")

    avoided = _by_model(former)
    for cls, name, path, xmlid, row, digest in changed:
        Model = env["tvbo." + _camel_to_snake(cls)].sudo()
        try:
            # A database error rolls back this record alone.
            with env.cr.savepoint():
                data, marked = _ground_truth(str(path), cls), bool(row)
                row = row or _unmarked_row(env, Model, data, former) or Model
                made = Model.browse(_create_record(env, Model._name, data, {FORMER: avoided}))
                if row:
                    former |= set() if marked else _parts(row, kept)
                    take_over(row, made)
                    made.unlink()
                if not marked:
                    IMD.create({"module": _INGEST_MODULE, "name": xmlid, "model": Model._name, "res_id": (row or made).id, "noupdate": True})
            digests[xmlid] = digest
            counts[cls, "replaced" if row else "created"] += 1
        except Exception as exc:  # noqa: BLE001
            digests.pop(xmlid, None)
            _audit(f"{cls}/{name} FAILED: {type(exc).__name__}: {exc}")
    _audit(f"records: {', '.join(f'{count} {cls} {what}' for (cls, what), count in counts.items()) or 'none changed'}")
    try:
        with env.cr.savepoint():
            left = _delete_unlinked(env, former)
        _audit(f"{len(former) - len(left)} rows of replaced and dropped records deleted, {len(left)} still linked")
        former = left
    except Exception as exc:  # noqa: BLE001
        _audit(f"rows of replaced and dropped records stay until the next seed: {type(exc).__name__}: {exc}")
    settings.set_param(_STORED, json.dumps({"digests": digests, "former": sorted(former)}))


def seed_database(env):
    """Bring the platform to the ground truth of the installed tvbo: the enums, the curated records (:func:`_seed_records`) and the details of studies. In what users saved it changes only what cannot be read otherwise: the empty details of a study, and the module of a function that tvbo moved."""
    from tvbo.explore import database as registry
    from tvbo.specify.datamodel import pydantic as datamodel

    _close_backend(env)
    env["tvbo.model_share"].repair()
    _seed_enums(env, datamodel)
    _audit("enums seeded")
    _seed_records(env, registry)
    _refill_study_details(env)
    _readdress_code(env)
    shares = env["tvbo.model_share"].sudo().search([])
    strays = {name: count for name in sorted(SCHEMA_MODELS) if (count := len(shares._stray_ids(name)))}
    _audit(f"records hidden because they have no sharing entry, the seed did not make them and no administrator added them to the library: {strays or 'none'}")
    _audit("DONE")
    comp = kg_completeness(env)
    _audit("KG_COMPLETENESS: %s%s" % (
        comp["verdict"],
        (" | short: " + ", ".join(comp["shortfalls"])) if comp["shortfalls"] else "",
    ))


def kg_completeness(env):
    """Per-category ground-truth coverage of the KG database side — the single source of truth for /kg/health, the deploy banner (emit_kg_summary), and CI.

    expected = ground-truth entries the registry enumerates for the category (minus path exclusions); actual = those of them that are here as the installed tvbo has them, so a record that could not be made or replaced counts as missing, and nested or dropped ones do not count. Verdict: KG_EMPTY if Dynamics is empty (public KG would show only the ontology), KG_DEGRADED if any category is below its ground-truth count, else KG_OK. Never raises: returns KG_UNKNOWN if the ground truth is missing."""
    try:
        from tvbo.explore import database as registry
    except ImportError as exc:  # pragma: no cover
        return {"verdict": "KG_UNKNOWN", "categories": {}, "shortfalls": ["tvbo unavailable: %s" % exc]}
    IMD = env["ir.model.data"].sudo()
    cats, shortfalls = {}, []
    digests = json.loads(env["ir.config_parameter"].sudo().get_param(_STORED, "{}")).get("digests", {})
    for pyd_cls_name, category in _INGEST:
        model_name = "tvbo." + _camel_to_snake(pyd_cls_name)
        try:
            names = {_xmlid(category, name) for name, _ in _entries(registry, category)}
            expected = len(names)
        except Exception:  # noqa: BLE001
            names, expected = set(), None
        actual = IMD.search_count([("module", "=", _INGEST_MODULE), ("model", "=", model_name), ("name", "in", list(names & digests.keys()))])
        ok = expected is not None and actual >= expected
        cats[category] = {"model": model_name, "expected": expected, "actual": actual, "ok": ok}
        if expected and actual < expected:
            shortfalls.append("%s %d/%d" % (category, actual, expected))
    if not cats.get("Dynamics", {}).get("actual"):
        verdict = "KG_EMPTY"
    elif shortfalls:
        verdict = "KG_DEGRADED"
    else:
        verdict = "KG_OK"
    return {"verdict": verdict, "categories": cats, "shortfalls": shortfalls}


def registry_coverage():
    """Registry categories whose data directory NO ``_INGEST`` entry covers.

    The software outage's second act was a category present in the ground-truth registry (``software/``) that ``_INGEST`` simply forgot to list, so 64 records never reached the KG. This catches that class of bug as a pure config check (no DB needed): every directory the registry exposes for enumeration must be ingested by some ``_INGEST`` entry. Alias categories that resolve to an already-ingested dir (``SimulationStudy``->studies, ``Palette``->themes) count as covered. Returns ``[]`` when fully covered."""
    try:
        from tvbo.explore import database as registry
        cats = dict(registry.CATEGORIES)
    except Exception:  # noqa: BLE001
        return []
    ingested_dirs = {cats[c] for _, c in _INGEST if c in cats}
    return [{"category": cat, "dir": d}
            for cat, d in sorted(cats.items()) if d not in ingested_dirs]


def post_init_hook(env):
    """Odoo post_init_hook (env). Never fail the install: ingestion problems are
    logged to the audit file; the module still installs so the platform comes up."""
    import traceback
    _audit("=== post_init_hook start ===")
    try:
        seed_database(env)
    except Exception:  # noqa: BLE001
        _audit("post_init_hook EXCEPTION:\n" + traceback.format_exc())
        _logger.exception("tvbo ingestion failed; module still installed")
