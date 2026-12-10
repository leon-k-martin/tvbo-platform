# -*- coding: utf-8 -*-
"""One page per knowledge-graph card, at a URL that can be shared.

A record ingested from the ground truth has a TVB-O IRI, and its page is the IRI's own page ``/ontology/<path>`` (served by :mod:`.ontology`), the one ``https://w3id.org/tvbo/<path>`` resolves to; ``/tvbo/kg/<type>/<id>`` sends there. A record made on the platform has no IRI, and ``/tvbo/kg/<type>/<id>`` is its page; an experiment's copy of a library record sends to that record's page. Both are the template ``tvbo.ontology_term`` with the values :func:`values` gives.
"""
import json
from urllib.parse import urlencode

from odoo import http
from odoo.http import request

from ..models import ingest
from .kg_api import _KG_ENTITY_CONFIG, _KG_TYPE_BY_MODEL, KnowledgeGraphAPI


def record_item(entity_type, record_id):
    """The knowledge-graph item of one record, as the browser's cards and modal read it, or ``None`` when the current user may not see it."""
    return next(iter(KnowledgeGraphAPI()._get_entity_items(entity_type, only=record_id)), None)


def values(title, iri, view=None, references=(), item=None, referenced_by=None, name=None):
    """The ``tvbo.ontology_term`` values of a page about *title*, whose identifier is *iri*: the RDF *view* and *references* of a TVB-O term (see ``term_resolver``), the knowledge-graph *item* of the record it is, or both. With *referenced_by*, a property's CURIE, the page is the full list of the terms that point at *iri* through it; *name* is the term's path under ``/ontology/``."""
    view = view or {"blocks": [], "serialisations": []}
    if item:
        browse = f"/tvbo/kg?open={item['type']}:{item['id']}"
    else:
        browse = "/tvbo/kg?" + urlencode({"open": f"iri:{iri}", "q": title})
    return {
        **view,
        "additional_title": title,
        "title": title,
        "iri": iri,
        "references": references,
        "referenced_by": referenced_by,
        "name": name,
        "item": item,
        "item_json": json.dumps(item, default=str) if item else None,
        "browse": browse,
    }


class CardPages(http.Controller):

    @http.route("/tvbo/kg/<string:entity_type>/<int:record_id>", type="http", auth="public", methods=["GET"], website=True)
    def card(self, entity_type, record_id, **kw):
        """The page of one knowledge-graph record: the record's TVB-O IRI page when it has one, the library record's page for an experiment's copy of one, else its own page here; 404 for a record the user may not see."""
        if entity_type not in _KG_ENTITY_CONFIG:
            return request.not_found()
        item = record_item(entity_type, record_id)
        if not item:
            return request.not_found()
        if item["page"] != request.httprequest.path:
            return request.redirect(item["page"], code=302)
        return request.render("tvbo.ontology_term", values(item["title"], request.httprequest.base_url, item=item))


def item_at(path):
    """The knowledge-graph item of the record ingested for the TVB-O IRI path *path*, or ``None``."""
    record = ingest.record_at(request.env, path)
    return record_item(_KG_TYPE_BY_MODEL[record._name], record.id) if record and record._name in _KG_TYPE_BY_MODEL else None
