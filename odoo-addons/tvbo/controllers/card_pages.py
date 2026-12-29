# -*- coding: utf-8 -*-
"""One page per knowledge-graph card, at a URL that can be shared.

A record ingested from the ground truth has a TVB-O IRI, and its page is the IRI's own page ``/ontology/<path>`` (served by :mod:`.ontology`), the one ``https://w3id.org/tvbo/<path>`` resolves to; ``/tvbo/kg/<type>/<id>`` sends there. A record made on the platform has no IRI, and ``/tvbo/kg/<type>/<id>`` is its page; an experiment's copy of a library record sends to that record's page. Both are the template ``tvbo.ontology_term`` with the values :func:`values` gives.
"""
import base64
import json
import logging
import re
import unicodedata
from urllib.parse import urlencode

from odoo import http
from odoo.http import request
from rdflib.namespace import OWL, SKOS
from tvbo.specify.records import to_dict, to_yaml
from tvbo_ui import apart

from ..models import ingest
from .assets import json_payload
from .kg_api import _KG_ENTITY_CONFIG, _KG_TYPE_BY_MODEL, KnowledgeGraphAPI, written_by_tvbo
from .records import validate_record
from .ui import visitor
from .visibility import visible_record

_logger = logging.getLogger(__name__)

CODE_FORMATS = {"numpy": ("NumPy", ".py"), "jax": ("JAX", ".py"), "tvb": ("TVB", ".py"), "julia": ("Julia", ".jl"), "neuroml": ("NeuroML", ".xml")}
"""The code tvbo writes for a model, by its format name: the label the Download menu shows and the file's suffix."""
KINDS_WITH_NARROWER = (str(OWL.Class), str(SKOS.Concept))
"""The types of term under which a narrower term can be proposed."""


def code_formats(entity_type):
    """The :data:`CODE_FORMATS` offered for a record of *entity_type*: none for a type tvbo writes no code for (:func:`.kg_api.written_by_tvbo`)."""
    return CODE_FORMATS if written_by_tvbo(entity_type) else {}


def record_item(entity_type, record_id):
    """The knowledge-graph item of one record, as the browser's cards and modal read it, or ``None`` when the current user may not see it."""
    return next(iter(KnowledgeGraphAPI()._get_entity_items(entity_type, only=record_id)), None)


def _total(groups):
    """How many terms the "Referenced by" *groups* hold together."""
    return sum(group["total"] for group in groups)


def forum_topics(iri, intents):
    """The community forum's topics about the TVB-O term *iri*, latest activity first, and the links that start a post about it for each of *intents* (``controllers.forum.INTENTS``); ``None`` without the forum."""
    forum = request.env.ref("tvbo.forum_community", raise_if_not_found=False)
    if not forum:
        return None
    ask = f"/forum/{request.env['ir.http']._slug(forum)}/ask?"
    return {
        "topics": request.env["forum.post"].search([("forum_id", "=", forum.id), ("parent_id", "=", False), ("state", "in", ("active", "close")), ("can_view", "=", True), ("term_iri", "=", iri)], order="last_activity_date desc"),
        "ask": {intent: ask + urlencode({"intent": intent, "term": iri}) for intent in intents},
    }


def values(title, iri, view=None, references=(), item=None, referenced_by=None, name=None, graphs=None, share=None):
    """The ``tvbo.ontology_term`` values of a page about *title*, whose identifier is *iri*: the RDF *view*, *references* and *graphs* (its ``neighbourhood`` and its ``statements`` drawn as ``term_resolver.neighbourhood`` lays them out) of a TVB-O term, the knowledge-graph *item* of the record it is, or both. ``sections`` splits the references into the term's place in the ontology and what refers to it, ``tabs`` names the tabs the page has, ``discussion`` holds the forum's topics about a term (:func:`forum_topics`), and ``code_formats`` lists the code tvbo can write for the record. With *referenced_by*, a property's CURIE, the page is the full list of the terms that point at *iri* through it; *name* is the term's path under ``/ontology/``. *share* is the sharing entry of a saved element, which names its owner and its state and gives the owner the way to edit it."""
    view = view or {"blocks": [], "serialisations": []}
    sections = [(heading, [group for group in references if group["hierarchy"] == hierarchy]) for heading, hierarchy in (("In the ontology", True), ("Referenced by", False))]
    term = view["blocks"][0] if view["blocks"] else None
    narrower = term and any(rdf_type["href"] in KINDS_WITH_NARROWER for rdf_type in term["types"])
    discussion = term and not referenced_by and forum_topics(iri, ("change", "new", "question") if narrower else ("change", "question"))
    used_by = sum(summary["count"] for summary in (item or {}).get("used_by", {}).values())
    tabs = [(key, label) for key, label, shown in (
        ("report", "Report", item and item.get("report_url")),
        ("ontology", f"In the ontology ({_total(sections[0][1]):,})", sections[0][1]),
        ("relations", f"Referenced by ({_total(sections[1][1]) + used_by:,})", sections[1][1] or used_by),
        ("vocabularies", f"Other vocabularies ({len(term['mappings']) if term else 0})", term and term["mappings"]),
        ("metadata", "Metadata", item),
        ("statements", f"All statements ({sum(len(block['rows']) for block in view['blocks'])})", term),
        ("discussion", f"Discussion ({len(discussion['topics']) if discussion else 0})", discussion),
    ) if shown]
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
        "sections": sections,
        "tabs": tabs,
        "tab_keys": [key for key, _ in tabs],
        "referenced_by": referenced_by,
        "name": name,
        "item": item,
        "item_json": json.dumps(item, default=str) if item else None,
        "browse": browse,
        "share": share,
        "is_owner": bool(share) and share.owner_user_id == request.env.user,
        "graphs": graphs,
        "discussion": discussion,
        "graphs_json": {key: json.dumps(drawing) for key, drawing in (graphs or {}).items()},
        "code_formats": [(code_format, label, suffix) for code_format, (label, suffix) in code_formats(item and item["type"]).items()],
    }


def _download(body, name, suffix, content_type):
    """*body* as a file download named after *name* with *suffix*, the name reduced to ASCII because HTTP headers are Latin-1 and labels can hold em-dashes or Greek letters."""
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    filename = re.sub(r"[^\w.-]+", "_", ascii_name).strip("_") or "record"
    return request.make_response(body, headers=[("Content-Type", content_type), ("Content-Disposition", f'attachment; filename="{filename}{suffix}"')])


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
        return request.render("tvbo.ontology_term", values(item["title"], request.httprequest.base_url, item=item, share=request.env["tvbo.model_share"].sudo().of(_KG_ENTITY_CONFIG[entity_type]["model"], record_id)))

    @http.route("/tvbo/kg/<string:entity_type>/<int:record_id>/<any(yaml,json,report,bundle):view>", type="http", auth="public", methods=["GET"])
    def card_view(self, entity_type, record_id, view, **kw):
        """One knowledge-graph record as a file: ``yaml`` as tvbo loads it, ``json`` as the editor opens it, ``report`` as the Markdown tvbo writes about a model, and ``bundle`` as an experiment's zip with its connectome. 404 for a record the user may not see and for a view its type does not have, 422 with the reason for a record the schema or tvbo refuses."""
        if view == "report" and not written_by_tvbo(entity_type) or view == "bundle" and entity_type != "experiment":
            return request.not_found()
        return self._written(entity_type, record_id, getattr(self, f"_as_{view}"))

    @http.route("/tvbo/kg/<string:entity_type>/<int:record_id>/code/<string:code_format>", type="http", auth="public", methods=["GET"])
    def card_code(self, entity_type, record_id, code_format, **kw):
        """One model as the code tvbo writes for it in *code_format*; 404 for a format not offered for the type (:func:`code_formats`) or a record the user may not see, 422 for a model the schema or the format refuses."""
        if code_format not in code_formats(entity_type):
            return request.not_found()
        return self._written(entity_type, record_id, lambda obj, name: _download(apart.call("write", spec=to_dict(obj), cls=type(obj).__name__, format=code_format), name, CODE_FORMATS[code_format][1], "text/plain; charset=utf-8"))

    def _written(self, entity_type, record_id, write):
        """What *write* makes of the record, given it as a validated tvbo object and its name."""
        model_name = _KG_ENTITY_CONFIG.get(entity_type, {}).get("model")
        record = model_name and visible_record(model_name, record_id)
        if not record:
            return request.not_found()
        obj, errors = validate_record(record)
        if errors:
            return json_payload({"error": "validation_error", "errors": errors}, status=422)
        try:
            with apart.turn(visitor()):
                return write(obj, record.display_name or f"{entity_type}_{record_id}")
        except Exception as exc:  # noqa: BLE001 - tvbo refuses a record with errors of many kinds
            _logger.info("tvbo wrote no file of %s %s: %s", entity_type, record_id, exc)
            return json_payload({"error": "cannot_write", "errors": str(exc)}, status=422)

    def _as_yaml(self, obj, name):
        return _download(to_yaml(obj), name, ".yaml", "application/x-yaml; charset=utf-8")

    def _as_json(self, obj, name):
        return json_payload(obj.model_dump(mode="json", by_alias=True, exclude_none=True))

    def _as_report(self, obj, name):
        return _download(apart.call("write", spec=to_dict(obj), cls=type(obj).__name__), name, ".md", "text/markdown; charset=utf-8")

    def _as_bundle(self, obj, name):
        return _download(base64.b64decode(apart.call("bundle", spec=to_dict(obj))), name, "_bundle.zip", "application/zip")


def item_at(path):
    """The knowledge-graph item of the record ingested for the TVB-O IRI path *path*, or ``None``."""
    record = ingest.record_at(request.env, path)
    return record_item(_KG_TYPE_BY_MODEL[record._name], record.id) if record and record._name in _KG_TYPE_BY_MODEL else None
