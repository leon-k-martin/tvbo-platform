# -*- coding: utf-8 -*-
"""A stored record as the tvbo object it states: Odoo's rows resolved into nested data, cleaned of Odoo's placeholders, under the schema's slot names, and validated by tvbo. The YAML download, the editor, the REST API, the bundle and the automated checks of a submission all read a record through :func:`validate_record`."""
import copy

from ..models import schema_models
from ..models.ingest import unset_fields
from .visibility import read_visible


def schema_class(model_name):
    """The tvbo schema class an Odoo model *model_name* holds records of: ``tvbo.coupling_function`` holds ``CouplingFunction``."""
    return ''.join(part.title() for part in model_name.removeprefix('tvbo.').split('_'))


_ODOO_METADATA = {'id', 'display_name', 'create_uid', 'create_date', 'write_uid', 'write_date'}
"""What Odoo keeps about every record. A schema slot renamed to stay clear of it (``record_id`` for ``id``) holds a value of the record and is not among these."""


def _clean(value):
    """*value* without Odoo's metadata keys and what is empty, recursively."""
    if isinstance(value, list):
        cleaned = [_clean(v) for v in value]
        cleaned = [v for v in cleaned if v not in (None, {}, [])]
        return cleaned
    if isinstance(value, dict):
        out = {}
        for k, v in value.items():
            if k in _ODOO_METADATA:
                continue
            cv = _clean(v)
            if cv is None or cv == [] or cv == {}:
                continue
            out[k] = cv
        return out
    return value


_SLOTS = {field: slot for slot, field in schema_models.RENAMED_SLOTS.items()}
"""The schema slot of each Odoo field the generator renamed."""


def _rename_reserved(value):
    """Recursively restore schema slot names from Odoo's field-name renames."""
    if isinstance(value, list):
        return [_rename_reserved(v) for v in value]
    if isinstance(value, dict):
        return {_SLOTS.get(k, k): _rename_reserved(v) for k, v in value.items()}
    return value


def _flatten_parent_links(value):
    """*value* with the slots each record inherits beside its own. The generated models keep what a class inherits in a linked record under ``<parent>_id``, an Integrator's Solver slots under ``solver_id``, where the schema has them on the record itself; a slot both hold is the record's own."""
    if isinstance(value, list):
        return [_flatten_parent_links(v) for v in value]
    if not isinstance(value, dict):
        return value
    inherited, own = {}, {}
    for k, v in value.items():
        v = _flatten_parent_links(v)
        if k.endswith('_id') and isinstance(v, dict):
            inherited.update(v)
        else:
            own[k] = v
    return {**inherited, **own}


def is_enum(recordset):
    """Whether *recordset* holds the values of a schema enum, the only generated models with a ``technical_name``."""
    return 'technical_name' in recordset._fields and 'name' in recordset._fields


def _resolve_record_deep(record):
    """Deep-resolve an Odoo record to a nested dict.

    Each record is resolved once and deep-copied on reuse, so a record referenced from many places is not resolved again each time, and a record met again below itself is cut to its name, which breaks reference cycles. This keeps complex experiments (e.g. bifurcation continuations that re-reference a Dynamics) fast instead of exploding.

    Relations to models outside the schema (users, platform and HR records) are dropped, so a sudo caller can never walk out of the schema, and so are linked records the current user may not see (:func:`read_visible`).
    """
    below, memo, hidden_ids = set(), {}, record.env['tvbo.model_share'].hidden_ids()

    def resolve(record):
        if not record:
            return None
        key = (record._name, record.id)
        if key in memo:
            return copy.deepcopy(memo[key])
        if key in below:
            return {'name': record.name} if 'name' in record._fields else None
        below.add(key)
        try:
            [data] = read_visible(record, hidden_ids)
            for field_name in unset_fields(record):
                del data[field_name]
            for name, value in data.items():
                field = record._fields[name]
                if value is False and field.type not in ('boolean', 'json'):
                    data[name] = None
                if not field.relational or not value:
                    continue
                linked = record.env[field.comodel_name].browse(value[0] if field.type == 'many2one' else value)
                if is_enum(linked):  # the permissible-value strings the schema expects
                    data[name] = linked.name if field.type == 'many2one' else linked.mapped('name')
                elif field.type == 'many2one':
                    data[name] = resolve(linked)
                else:
                    data[name] = [resolve(one) for one in linked]
        finally:
            below.discard(key)
        memo[key] = data
        return data

    return resolve(record)


def _fold_experiment(data):
    """*data*, a stored experiment under its schema slot names, as tvbo reads it. Its derived observations are kept in a relation of their own, and belong among its ``observations``. The node count of a network that names its nodes or a connectome follows from those, and the stored one may be a placeholder."""
    if derived := data.pop('derived_observations', None):
        data['observations'] = [*data.get('observations', []), *derived]
    network = data.get('network') or {}
    if any(network.get(name) for name in ('nodes', 'bids_dir', 'data_file', 'parcellation', 'tractogram')):
        network.pop('number_of_nodes', None)
    return data


def validate_record(record):
    """The generated model's *record* as a validated tvbo object, and the errors: ``(object, None)``, or ``(None, [pydantic errors])`` for one the schema refuses. Links to records the current user may not see are left out; whether they may see the record itself is the caller's to check."""
    from pydantic import ValidationError

    from ..models import pydantic_loader

    class_name = schema_class(record._name)
    data = _rename_reserved(_flatten_parent_links(_clean(_resolve_record_deep(record.sudo())) or {}))
    if class_name == 'SimulationExperiment':
        data = _fold_experiment(data)
    try:
        return pydantic_loader.validate(data, class_name, drop_unknown=True), None  # platform-only fields are no schema slots
    except ValidationError as error:
        return None, error.errors()
