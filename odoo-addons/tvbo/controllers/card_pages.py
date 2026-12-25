# -*- coding: utf-8 -*-
"""One page per knowledge-graph card, at a URL that can be shared.

A record ingested from the ground truth has a TVB-O IRI, and its page is the IRI's own page ``/ontology/<path>`` (served by :mod:`.ontology`), the one ``https://w3id.org/tvbo/<path>`` resolves to; ``/tvbo/kg/<type>/<id>`` sends there. A record made on the platform has no IRI, and ``/tvbo/kg/<type>/<id>`` is its page; an experiment's copy of a library record sends to that record's page. Both are the template ``tvbo.ontology_term`` with the values :func:`values` gives.
"""
import json
from urllib.parse import urlencode

from odoo import http
from odoo.http import request
from rdflib.namespace import OWL, SKOS

from ..models import ingest
from ..record_code import refuses_code_in_records
from .assets import json_payload
from .building_blocks_api import validate_experiment, validate_instance
from .kg_api import _KG_ENTITY_CONFIG, _KG_TYPE_BY_MODEL, KnowledgeGraphAPI
from .model_configurator import file_download, yaml_attachment
from .visibility import visible_record

CODE_FORMATS = {"numpy": ("NumPy", ".py"), "jax": ("JAX", ".py"), "tvb": ("TVB", ".py"), "julia": ("Julia", ".jl"), "neuroml": ("NeuroML", ".xml")}
"""The code tvbo writes for a model, by its format name: the label the Download menu shows and the file's suffix."""
CODE_TYPES = ("dynamics",)
"""The knowledge-graph types whose records tvbo can write as code."""
KINDS_WITH_NARROWER = (str(OWL.Class), str(SKOS.Concept))
"""The types of term under which a narrower term can be proposed."""


def code_formats(entity_type):
    """The :data:`CODE_FORMATS` offered for a record of *entity_type*: none for a type tvbo writes no code for, and none with a tvbo that would run the record's text (:func:`refuses_code_in_records`)."""
    return CODE_FORMATS if entity_type in CODE_TYPES and refuses_code_in_records() else {}


def record_item(entity_type, record_id):
    """The knowledge-graph item of one record, as the browser's cards and modal read it, or ``None`` when the current user may not see it."""
    return next(iter(KnowledgeGraphAPI()._get_entity_items(entity_type, only=record_id)), None)


def schema_class(model_name):
    """The tvbo schema class an Odoo model *model_name* holds records of: ``tvbo.coupling_function`` holds ``CouplingFunction``."""
    return "".join(part.title() for part in model_name.removeprefix("tvbo.").split("_"))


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


def values(title, iri, view=None, references=(), item=None, referenced_by=None, name=None, graphs=None):
    """The ``tvbo.ontology_term`` values of a page about *title*, whose identifier is *iri*: the RDF *view*, *references* and *graphs* (its ``neighbourhood`` and its ``statements`` drawn as ``term_resolver.neighbourhood`` lays them out) of a TVB-O term, the knowledge-graph *item* of the record it is, or both. ``sections`` splits the references into the term's place in the ontology and what refers to it, ``tabs`` names the tabs the page has, ``discussion`` holds the forum's topics about a term (:func:`forum_topics`), and ``code_formats`` lists the code tvbo can write for the record. With *referenced_by*, a property's CURIE, the page is the full list of the terms that point at *iri* through it; *name* is the term's path under ``/ontology/``."""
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
        "graphs": graphs,
        "discussion": discussion,
        "graphs_json": {key: json.dumps(drawing) for key, drawing in (graphs or {}).items()},
        "code_formats": [(code_format, label, suffix) for code_format, (label, suffix) in code_formats(item and item["type"]).items()],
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

    @http.route("/tvbo/kg/<string:entity_type>/<int:record_id>/yaml", type="http", auth="public", methods=["GET"])
    def card_yaml(self, entity_type, record_id, **kw):
        """One knowledge-graph record as the YAML file tvbo loads (``Dynamics.from_file`` and the like), checked against the schema; 404 for a record the user may not see, 422 with the schema's errors for one that does not satisfy it."""
        model_name = _KG_ENTITY_CONFIG.get(entity_type, {}).get("model")
        record = model_name and visible_record(model_name, record_id)
        if not record:
            return request.not_found()
        if model_name == "tvbo.simulation_experiment":
            obj, errors = validate_experiment(record_id)
        else:
            obj, errors = validate_instance(schema_class(model_name), record_id)
        if errors:
            return json_payload({"error": "validation_error", "errors": errors}, status=422)
        return yaml_attachment(obj, record.display_name or f"{entity_type}_{record_id}")

    @http.route("/tvbo/kg/<string:entity_type>/<int:record_id>/code/<string:code_format>", type="http", auth="public", methods=["GET"])
    def card_code(self, entity_type, record_id, code_format, **kw):
        """One model as the code tvbo writes for it in *code_format*; 404 for a format not offered for the type (:func:`code_formats`) or a record the user may not see, 422 for a model the schema or the format refuses."""
        if code_format not in code_formats(entity_type):
            return request.not_found()
        model_name = _KG_ENTITY_CONFIG[entity_type]["model"]
        record = visible_record(model_name, record_id)
        if not record:
            return request.not_found()
        obj, errors = validate_instance(schema_class(model_name), record_id)
        try:
            code = None if errors else obj.render_code(code_format)
        except ValueError as exc:
            errors = str(exc)
        if errors:
            return json_payload({"error": "cannot_render", "errors": errors}, status=422)
        return file_download(code, record.display_name or f"{entity_type}_{record_id}", CODE_FORMATS[code_format][1], "text/plain")


def item_at(path):
    """The knowledge-graph item of the record ingested for the TVB-O IRI path *path*, or ``None``."""
    record = ingest.record_at(request.env, path)
    return record_item(_KG_TYPE_BY_MODEL[record._name], record.id) if record and record._name in _KG_TYPE_BY_MODEL else None
