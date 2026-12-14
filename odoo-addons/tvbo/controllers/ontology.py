# -*- coding: utf-8 -*-
"""Dereference TVB-O term IRIs: ``https://w3id.org/tvbo/<term>`` answers 303 with ``/ontology/<term>``.

The resolution itself lives in :mod:`..term_resolver`, which imports nothing from Odoo; this controller only reads the request and builds the response. ``cors='*'`` makes Odoo send ``Access-Control-Allow-Origin: *`` on every response of these routes and answer CORS preflights.
"""
from odoo import http
from odoo.http import request
from rdflib.namespace import SKOS

from .. import term_resolver
from . import card_pages
from .assets import json_payload


class OntologyTerms(http.Controller):

    @http.route(["/ontology", "/ontology/"], type="http", auth="public", methods=["GET"], csrf=False, cors="*")
    def ontology(self, **kw):
        """Send the ontology root to its documentation."""
        return request.redirect(term_resolver.DOCS_URL, code=302, local=False)

    @http.route("/ontology/<path:term>", type="http", auth="public", methods=["GET"], csrf=False, cors="*", website=True)
    def term(self, term, **kw):
        """Describe one term as HTML or RDF, chosen by its path suffix or else the ``Accept`` header; 404 when the ontology says nothing about it.

        The HTML page is the term's card in the site's layout: its RDF description, the named terms that point at it ("Referenced by", or with ``?referenced-by=<property CURIE>`` the full list of one group) and, for a record ingested from the ground truth, the record as the knowledge graph shows it. The RDF answers are the description alone."""
        name, media_type, negotiated = term_resolver.requested_format(term, request.httprequest.accept_mimetypes)
        headers = [("Vary", "Accept")] if negotiated else []
        iri = term_resolver.term_iri(name)
        graph = term_resolver.ontology_graph()
        description = term_resolver.describe(graph, iri)
        if media_type != term_resolver.HTML or not description or kw.get("graph") == "json":
            request.future_response.headers.remove("Set-Cookie")  # the site layout's language cookie belongs to the HTML page only
        if not description:
            body = f"Not a TVB-O term: {iri}\n"
            return request.make_response(body, headers + [("Content-Type", term_resolver.content_type("text/plain"))], status=404)
        if media_type == term_resolver.HTML and kw.get("graph") == "json":
            return json_payload(term_resolver.neighbours(graph, iri, term_resolver.references(graph, iri)), headers=headers)
        if media_type == term_resolver.HTML:
            view, item, prop = term_resolver.html_view(description, iri, name, graph), card_pages.item_at(name), kw.get("referenced-by")
            references = term_resolver.references(graph, iri, prop=prop)
            title = next((str(label) for label in description.objects(iri, SKOS.prefLabel)), None) or (item and item["title"]) or view["blocks"][0]["label"]  # a study's item names its paper, its rdfs:label only the citekey
            graphs = None if prop else {"neighbourhood": term_resolver.neighbourhood(graph, iri, references, title=title), "statements": term_resolver.neighbourhood(graph, iri, references, statements=True, title=title)}
            return request.render("tvbo.ontology_term", card_pages.values(title, str(iri), view, references, item, prop, name, graphs), headers=headers)
        body = term_resolver.serialise(description, media_type)
        return request.make_response(body, headers + [("Content-Type", term_resolver.content_type(media_type))])
