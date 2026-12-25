# -*- coding: utf-8 -*-
"""What the current user may see of the schema records, by ``ModelShare.hidden_ids``: the records and links a public read path gives out."""
from odoo.http import request

from ..models.ingest import SCHEMA_MODELS


def visible_records(model_name, domain=(), **search):
    """The records of ``model_name`` matching *domain* that the current user may see (``ModelShare.visibility_domain``), read under sudo. Further arguments go to ``search``."""
    return request.env[model_name].sudo().search([*domain, *request.env['tvbo.model_share'].visibility_domain(model_name)], **search)


def visible_record(model_name, rec_id):
    """Record ``rec_id`` of ``model_name`` as :func:`visible_records` gives it: empty when it is missing or hidden from the current user."""
    return visible_records(model_name, [('id', '=', rec_id)])


def visible(records, hidden_ids):
    """Those of *records* the current user may see, by *hidden_ids* (``ModelShare.hidden_ids``): a record that is visible never shows one it links that is hidden."""
    return records.filtered(lambda record: record.id not in hidden_ids(records._name))


def visible_along(records, path, hidden_ids):
    """The records the dotted relation *path* leads to from *records*, through visible records only."""
    for name in path.split('.'):
        records = visible(records.mapped(name), hidden_ids)
    return records


def read_visible(records, names=None, hidden_ids=None):
    """``records.read(names)`` for a public route, every field when no *names* are given: without the links that leave the schema (users, platform records) and without those to records the current user may not see."""
    fields = {name: field for name, field in records._fields.items() if (not names or name in names) and (not field.relational or field.comodel_name in SCHEMA_MODELS)}
    hidden_ids = hidden_ids or records.env['tvbo.model_share'].hidden_ids()
    rows = records.read(list(fields))
    for name, field in fields.items():
        if not field.relational:
            continue
        hidden = hidden_ids(field.comodel_name)
        for row in rows:
            if field.type != 'many2one':
                row[name] = [linked for linked in row[name] if linked not in hidden]
            elif row[name] and row[name][0] in hidden:
                row[name] = False
    return rows
