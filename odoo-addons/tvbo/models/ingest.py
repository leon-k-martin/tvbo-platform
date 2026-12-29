# -*- coding: utf-8 -*-
"""One-flow ingestion: tvbo ground-truth YAML -> validated -> Odoo records.

Run as the module's ``post_init_hook``. There is a single path from the canonical
data to the platform database:

    tvbo/explore/database/<category>/*.yaml
        -> tvbo.explore.database (enumerate/resolve)
        -> tvbo.specify.sources.yaml_loader (validate against tvbo's Pydantic models)
        -> recursive Odoo create()

Because the Odoo models are generated from the same LinkML schema (alias-aware), the validated pydantic field names line up 1:1 with the Odoo fields — the only remapping needed is the generator's ``RENAMED_SLOTS`` for slots named after Odoo's record API (e.g. id->record_id, env->record_env). Enums are seeded from the generated pydantic Enum classes so the values stored in lookup models are exactly the values the data uses.
"""
import collections
import enum as _enum
import functools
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
"""Synthetic module namespace for the external IDs that make ingestion idempotent. Each ingested ground-truth record gets an ir.model.data row keyed by its category and its :func:`_entries` key here, so a re-run skips what already exists, the field-agnostic equivalent of Odoo's own data-file idempotency. It is not a real addon, so it never enters the module graph and `-u tvbo`'s orphan cleanup never prunes these rows."""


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
        rec = Model.search(named + _linkable(env, comodel), limit=1)
        if not rec and "name" in Model._fields:
            rec = _made(cache, Model.create({"name": key}))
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
    """Return ``(odoo_field, value)`` identifying this record for idempotency, or ``(None, None)``. Prefers the schema id (stored under its ``RENAMED_SLOTS`` field), then name, then label — whichever the model actually has and the data provides. Lets the seed run on every deploy as a gap-filling migration (skip what already exists) instead of a one-shot that needs an empty DB / RESET_DB."""
    for schema_key in ("id", "name", "label"):
        odoo_field = RENAMED_SLOTS.get(schema_key, schema_key)
        if odoo_field in Model._fields and data.get(schema_key) not in (None, ""):
            return odoo_field, data[schema_key]
    return None, None


def _unmarked_row(env, Model, data):
    """The row the seed made for *data* before markers existed, to adopt instead of making a twin. None unless exactly one unmarked row made by the superuser has its natural key: keys repeat (twenty atlases are named Schaefer2018), and a row a user made stays theirs."""
    field, value = _natural_key(Model, data)
    if not field:
        return None
    prior = Model.search([(field, "=", value), ("create_uid", "=", SUPERUSER_ID)], limit=2)
    return prior if len(prior) == 1 and not markers(env, Model._name, prior.ids) else None


def _create_record(env, model_name, data, cache):
    """Recursively create an Odoo record from a schema-shaped dict; return id."""
    if model_name not in env:
        return None
    Model = env[model_name].sudo()
    fields = Model._fields
    vals = {}
    for key, value in (data or {}).items():
        if value is None:
            continue
        fname = RENAMED_SLOTS.get(key, key)
        f = fields.get(fname)
        if f is None:
            continue  # field not on this model (e.g. schema extra) -> skip
        try:
            # Per-field savepoint: a field whose value triggers a DB error (a bad
            # nested create, a non-castable value) must NOT abort the surrounding
            # transaction and cascade InFailedSqlTransaction onto every following
            # field/record. The savepoint rolls that one field back to a clean
            # cursor; we skip it and keep the rest of the record.
            with env.cr.savepoint():
                t = f.type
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
                elif t == "many2one":
                    rid = _resolve_one(env, f.comodel_name, value, cache)
                    if rid:
                        vals[fname] = rid
                elif t in ("many2many", "one2many"):
                    ids = _resolve_many(env, f.comodel_name, value, cache)
                    if ids:
                        vals[fname] = [(6, 0, ids)]
        except Exception as exc:  # noqa: BLE001
            # Degrade gracefully: skip the problematic field, keep the record.
            vals.pop(fname, None)
            _logger.warning("tvbo ingest: %s.%s skipped (%s)", model_name, fname, exc)
    record = _made(cache, Model.create(vals))
    store_as_given(record, _json_zeros(record, vals))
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


def _refill_axis_parameters(env, registry):
    """Refill the empty ``parameter`` of exploration axes on ingested experiments from ground truth, matching each exploration by name and its axes by order; an exploration whose axis count no longer matches is logged and left alone. The seed skips experiments it already has, so this is what repairs an ingested axis whose value was lost."""
    refilled = 0
    for name, path in _entries(registry, "SimulationExperiment"):
        experiment = env.ref(f"{_INGEST_MODULE}.{_xmlid('SimulationExperiment', name)}", raise_if_not_found=False) or env["tvbo.simulation_experiment"]
        broken = experiment.sudo().explorations.filtered(lambda exploration: not all(exploration.space.mapped("parameter")))
        if not broken:
            continue
        try:
            data = _ground_truth(str(path), "SimulationExperiment")
        except Exception as exc:  # noqa: BLE001
            _audit(f"SimulationExperiment/{name}: axis refill FAILED: {type(exc).__name__}: {exc}")
            continue
        truth = {exploration.get("name"): _items(exploration.get("space")) for exploration in _items(data.get("explorations"))}
        for exploration in broken:
            axes = exploration.space.sorted("id")
            items = truth.get(exploration.name, [])
            if len(items) != len(axes):
                _audit(f"SimulationExperiment/{name}: exploration {exploration.name} has {len(axes)} axes, ground truth {len(items)}; left as is")
                continue
            for axis, item in zip(axes, items):
                if not axis.parameter and item.get("parameter"):
                    axis.parameter = item["parameter"]
                    refilled += 1
    _audit(f"exploration axes: {refilled} empty parameter(s) refilled from ground truth")


def _refill_zeros(env, registry):
    """Give the ingested records the zeros their ground truth has and an older seed lost in JSON fields. It reads every ground-truth file, so it runs until it went through once without a failure."""
    settings = env["ir.config_parameter"].sudo()
    if settings.get_param("tvbo.zeros_refilled"):
        return
    refilled, failed = 0, False

    def fill(record, data):
        nonlocal refilled
        values = {RENAMED_SLOTS.get(key, key): value for key, value in data.items() if value is not None and RENAMED_SLOTS.get(key, key) in record._fields}
        lost = {name: value for name, value in _json_zeros(record, values).items() if record[name] is False}
        store_as_given(record, lost)
        refilled += len(lost)
        for name, value in values.items():
            field = record._fields[name]
            if field.type == "many2one" and isinstance(value, dict) and record[name]:
                fill(record[name], value)
            elif field.type in ("one2many", "many2many") and "name" in env[field.comodel_name]._fields:
                held = {child.name: child for child in record[name]}
                for item in _items(value):
                    if isinstance(item, dict) and item.get("name") in held:
                        fill(held[item["name"]], item)

    for cls, _category in _INGEST:
        for name, path in _entries(registry, cls):
            record = env.ref(f"{_INGEST_MODULE}.{_xmlid(cls, name)}", raise_if_not_found=False)
            if not record:
                continue
            try:
                with env.cr.savepoint():
                    fill(record.sudo(), _ground_truth(str(path), cls))
            except Exception as exc:  # noqa: BLE001
                failed = True
                _audit(f"{cls}/{name}: refill of zeros FAILED: {type(exc).__name__}: {exc}")
    if not failed:
        settings.set_param("tvbo.zeros_refilled", "1")
    _audit(f"zeros: {refilled} refilled from ground truth")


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


def seed_database(env):
    """Post-install entry point: seed enums + building blocks from ground truth."""
    from tvbo.explore import database as registry
    from tvbo.specify.datamodel import pydantic as datamodel

    _close_backend(env)
    env["tvbo.model_share"].repair()
    _seed_enums(env, datamodel)
    _audit("enums seeded")

    cache = {}
    total = 0
    for pyd_cls_name, category in _INGEST:
        model_name = "tvbo." + _camel_to_snake(pyd_cls_name)
        if model_name not in env:
            _audit(f"no Odoo model {model_name}; skipping")
            continue
        try:
            entries = _entries(registry, category)
        except Exception as exc:  # noqa: BLE001
            _audit(f"cannot list {category}: {exc}")
            continue
        IMD = env["ir.model.data"].sudo()
        Model = env[model_name].sudo()
        ok = 0
        skipped = 0
        for name, path in entries:
            try:
                xmlid = _xmlid(category, name)
                # Savepoint per record: a DB-level error rolls back just this
                # record instead of aborting the whole install transaction.
                with env.cr.savepoint():
                    # Idempotent via an external id: if this (category, name) was
                    # already ingested AND its row still exists, skip it. Lets the
                    # seed run on every deploy as a gap-filling migration — no
                    # duplicates, no RESET_DB — and works for models with no natural
                    # key field (integrator, study). A marker whose row was deleted
                    # out from under it (e.g. an FK cascade bypassing the ORM, which
                    # would skip Odoo's own ir.model.data cleanup) is stale: drop it
                    # and re-create, so a dangling marker can never become a
                    # permanent gap in the KG.
                    marker = IMD.search([("module", "=", _INGEST_MODULE),
                                         ("name", "=", xmlid)], limit=1)
                    if marker:
                        if Model.browse(marker.res_id).exists():
                            skipped += 1
                            continue
                        marker.unlink()
                    data = _ground_truth(str(path), pyd_cls_name)
                    prior = _unmarked_row(env, Model, data)
                    if prior:
                        rec_id = prior.id
                        skipped += 1
                    else:
                        rec_id = _create_record(env, model_name, data, cache)
                        if rec_id:
                            ok += 1
                    if rec_id:
                        IMD.create({
                            "module": _INGEST_MODULE, "name": xmlid,
                            "model": model_name, "res_id": rec_id, "noupdate": True,
                        })
            except Exception as exc:  # noqa: BLE001
                _audit(f"{category}/{name} FAILED: {type(exc).__name__}: {exc}")
        _audit(f"{model_name} -> {ok} created, {skipped} already present / {len(entries)} total")
        total += ok
    _refill_axis_parameters(env, registry)
    _refill_zeros(env, registry)
    _refill_study_details(env)
    shares = env["tvbo.model_share"].sudo().search([])
    strays = {name: count for name in sorted(SCHEMA_MODELS) if (count := len(shares._stray_ids(name)))}
    _audit(f"records hidden because they have no sharing entry, the seed did not make them and no administrator added them to the library: {strays or 'none'}")
    _audit(f"DONE: {total} building-block records created this run")
    comp = kg_completeness(env)
    _audit("KG_COMPLETENESS: %s%s" % (
        comp["verdict"],
        (" | short: " + ", ".join(comp["shortfalls"])) if comp["shortfalls"] else "",
    ))


def kg_completeness(env):
    """Per-category ground-truth coverage of the KG database side — the single
    source of truth for /kg/health, the deploy banner (emit_kg_summary), and CI.

    expected = ground-truth entries the registry enumerates for the category
    (minus path exclusions); actual = number of ``__tvbo_ingest__`` external ids
    for that model, i.e. top-level ingested records, so nested-created rows never
    inflate it. Verdict: KG_EMPTY if Dynamics is empty (public KG would show only
    the ontology), KG_DEGRADED if any category is below its ground-truth count,
    else KG_OK. Never raises: returns KG_UNKNOWN if the ground truth is missing."""
    try:
        from tvbo.explore import database as registry
    except ImportError as exc:  # pragma: no cover
        return {"verdict": "KG_UNKNOWN", "categories": {}, "shortfalls": ["tvbo unavailable: %s" % exc]}
    IMD = env["ir.model.data"].sudo()
    cats, shortfalls = {}, []
    for pyd_cls_name, category in _INGEST:
        model_name = "tvbo." + _camel_to_snake(pyd_cls_name)
        try:
            expected = len(_entries(registry, category))
        except Exception:  # noqa: BLE001
            expected = None
        actual = (IMD.search_count([("module", "=", _INGEST_MODULE), ("model", "=", model_name)])
                  if model_name in env else 0)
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
