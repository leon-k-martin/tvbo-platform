# -*- coding: utf-8 -*-
"""Resolve TVB-O term IRIs to their descriptions, with no Odoo dependency.

``https://w3id.org/tvbo/<term>`` answers 303 with ``/ontology/<term>``, which :mod:`.controllers.ontology` serves from the functions here. A term's description is its Concise Bounded Description in the ontology shipped with the installed ``tvbo`` package, together with that of every ``<term>#<fragment>`` IRI, because a client strips the fragment before it dereferences a hash IRI such as ``MarkType#band``.
"""

import collections
import functools
import importlib.resources
import re
from typing import NamedTuple
from urllib.parse import quote, urldefrag, urlencode

from rdflib import OWL, RDF, RDFS, BNode, Graph, URIRef
from rdflib.collection import Collection
from rdflib.namespace import DCTERMS, SKOS

TERM_BASE = "https://w3id.org/tvbo/"
DOCS_URL = "https://virtual-twin.github.io/tvbo/ontology/"
HTML = "text/html"


class RdfFormat(NamedTuple):
    """An RDF serialisation of a term: its path suffix, rdflib serializer name and display title."""

    suffix: str
    serializer: str
    title: str


RDF_FORMATS = {
    "text/turtle": RdfFormat(".ttl", "turtle", "Turtle"),
    "application/ld+json": RdfFormat(".jsonld", "json-ld", "JSON-LD"),
    "application/rdf+xml": RdfFormat(".rdf", "xml", "RDF/XML"),
    "application/n-triples": RdfFormat(".nt", "nt", "N-Triples"),
}
MEDIA_TYPES = (HTML, *RDF_FORMATS)
LABELS = (RDFS.label, SKOS.prefLabel)
DESCRIPTIONS = (DCTERMS.description, SKOS.definition, RDFS.comment)
UNREFERENCING = (RDFS.isDefinedBy, SKOS.inScheme)
"""Properties that say where a term is defined rather than relate it to another term, left out of "Referenced by"."""
REFERENCE_HEADINGS = {RDFS.subClassOf: "Subclasses", RDF.type: "Instances"}
REFERENCES_SHOWN = 25
"""How many members a "Referenced by" group shows before it links to the full list."""


@functools.cache
def ontology_graph():
    """Return the ontology shipped in the installed ``tvbo`` package, parsed once per process."""
    source = importlib.resources.files("tvbo").joinpath("data", "ontology", "tvbo.owl")
    with importlib.resources.as_file(source) as path:
        return Graph().parse(path, format="xml")


def requested_format(term, accept):
    """Split a request path into the term name and the media type to answer in.

    A trailing ``.ttl``, ``.jsonld``, ``.rdf`` or ``.nt`` names the format and is not part of the name; any other dot, as in ``software/NetworkDynamics.jl``, belongs to the name. Without such a suffix the format is negotiated on `accept`, and HTML answers ``*/*`` or a request without ``Accept``.

    Args:
        term: The path after ``/ontology/``, as received.
        accept: The request's parsed ``Accept`` header, a werkzeug ``MIMEAccept``.

    Returns:
        ``(name, media_type, negotiated)``; `negotiated` is true when the answer depends on ``Accept``, so the response must vary on it.
    """
    for media_type, rdf_format in RDF_FORMATS.items():
        if term.endswith(rdf_format.suffix):
            return term.removesuffix(rdf_format.suffix), media_type, False
    return term, accept.best_match(MEDIA_TYPES, default=HTML), True


def term_iri(name):
    """Return the IRI of the term called `name`."""
    return URIRef(TERM_BASE + name)


def content_type(media_type):
    """Return the ``Content-Type`` value for `media_type`, declaring UTF-8 on text types."""
    return f"{media_type}; charset=utf-8" if media_type.startswith("text/") else media_type


def describe(graph, iri):
    """Return the CBD of `iri` in `graph` merged with the CBD of every ``<iri>#<fragment>`` subject.

    The result is empty when `graph` describes neither. It carries `graph`'s prefixes and binds ``tvbo`` to :data:`TERM_BASE`, so its Turtle reads in the ontology's own CURIEs.
    """
    description = Graph()
    for prefix, namespace in [*graph.namespaces(), ("tvbo", TERM_BASE)]:
        description.bind(prefix, namespace)
    for subject in [iri, *_fragment_terms(graph).get(str(iri), ())]:
        graph.cbd(subject, target_graph=description)
    return description


@functools.cache
def _fragment_terms(graph):
    """Map each IRI to the ``<IRI>#<fragment>`` subjects of `graph`, indexed once per graph because the served ontology never changes."""
    index = collections.defaultdict(list)
    for subject in set(graph.subjects()):
        if isinstance(subject, URIRef) and "#" in subject:
            index[subject.partition("#")[0]].append(subject)
    return index


def serialise(description, media_type):
    """Return `description` in the RDF serialisation that `media_type` names."""
    return description.serialize(format=RDF_FORMATS[media_type].serializer)


def html_view(description, iri, name):
    """Return the QWeb values of the page for the term `name`.

    ``blocks`` holds one entry per IRI the description is about, `iri` first, and ``serialisations`` links this term's four RDF forms under ``/ontology/``.
    """
    subjects = sorted({s for s in description.subjects() if isinstance(s, URIRef)}, key=lambda s: (s != iri, s))
    return {
        "blocks": [_block(description, subject) for subject in subjects],
        "serialisations": [
            {"media_type": media_type, "title": rdf_format.title, "href": "/ontology/" + quote(name + rdf_format.suffix)}
            for media_type, rdf_format in RDF_FORMATS.items()
        ],
    }


def _block(graph, subject):
    """Return the anchor, label, IRI, types, descriptions and predicate/object rows of `subject`."""
    return {
        "anchor": urldefrag(subject).fragment or None,
        "label": next((str(o) for p in LABELS for o in graph.objects(subject, p)), re.split("[/#]", subject)[-1]),
        "iri": str(subject),
        "types": [_node(graph, o) for o in graph.objects(subject, RDF.type)],
        "parents": [_node(graph, o) for o in sorted(graph.objects(subject, RDFS.subClassOf)) if isinstance(o, URIRef) and o != OWL.Thing],
        "descriptions": [str(o) for p in DESCRIPTIONS for o in graph.objects(subject, p)],
        "rows": _rows(graph, subject),
    }


def _rows(graph, subject):
    """Return the predicate/object pairs of `subject` in `graph`, sorted by predicate."""
    return [{"predicate": _node(graph, p), "object": _node(graph, o)} for p, o in sorted(graph.predicate_objects(subject))]


def _node(graph, term):
    """Return how the page shows `term`: an IRI links to itself, an RDF list is its members in order, any other blank node nests its own rows, a literal is its text."""
    if isinstance(term, BNode) and (term, RDF.first, None) in graph:
        return {"text": "", "href": None, "rows": None, "items": [_node(graph, member) for member in Collection(graph, term)]}
    if isinstance(term, BNode):
        return {"text": "", "href": None, "rows": _rows(graph, term), "items": None}
    if isinstance(term, URIRef):
        return {"text": _curie(graph, term), "href": str(term), "rows": None, "items": None}
    return {"text": str(term), "href": None, "rows": None, "items": None}


def _curie(graph, iri):
    """Return `iri` as a CURIE under one of `graph`'s prefixes, a TVB-O IRI no CURIE can express (``models/JansenRit/parameters/A``, ``ModelType#neural_mass``) as ``tvbo:<path>``, else the IRI itself."""
    try:
        return graph.namespace_manager.curie(iri, generate=False)
    except (KeyError, ValueError):
        return f"tvbo:{iri.removeprefix(TERM_BASE)}" if iri.startswith(TERM_BASE) else str(iri)


def references(graph, iri, prop=None):
    """Return the named terms of `graph` that point at `iri`, as the page's "Referenced by" groups.

    One group per property, worded from `iri`'s side ("Subclasses" for ``rdfs:subClassOf``, "Instances" for ``rdf:type``, else the property's CURIE), each with its ``total``, its first :data:`REFERENCES_SHOWN` members in label order, the CURIE that names it and the query (``full_list``) of the page that lists every member. With `prop`, a property's CURIE, only that group is returned, with every member.
    """
    found = collections.defaultdict(set)
    for predicate, subject in _referrers(graph).get(iri, ()):
        found[predicate].add(subject)
    groups = []
    for predicate, subjects in found.items():
        curie = _curie(graph, predicate)
        if prop is not None and curie != prop:
            continue
        members = sorted(subjects, key=lambda s: _label(graph, s).casefold())
        groups.append({
            "heading": REFERENCE_HEADINGS.get(predicate, curie),
            "property": curie,
            "full_list": "?" + urlencode({"referenced-by": curie}),
            "total": len(members),
            "members": [{**_node(graph, s), "text": _label(graph, s)} for s in (members if prop is not None else members[:REFERENCES_SHOWN])],
        })
    return sorted(groups, key=lambda g: (g["heading"] not in REFERENCE_HEADINGS.values(), g["heading"]))


@functools.cache
def _referrers(graph):
    """Map each IRI of `graph` to the ``(property, named term)`` pairs that point at it, indexed once per graph.

    A statement about a blank node (an ``owl:Restriction``, a member of an RDF list) is credited to the named term that owns the blank node; a list member is credited under the property that holds the list, so ``owl:unionOf`` rather than ``rdf:first``.
    """
    holders = {o: (s, p) for s, p, o in graph if isinstance(o, BNode)}
    index = collections.defaultdict(set)
    for s, p, o in graph:
        if not isinstance(o, URIRef) or p in UNREFERENCING or o == OWL.NamedIndividual:
            continue
        seen = set()
        while isinstance(s, BNode) and s not in seen and s in holders:
            seen.add(s)
            s, holder = holders[s]
            if p in (RDF.first, RDF.rest):
                p = holder
        if isinstance(s, URIRef) and s != o and p not in (RDF.first, RDF.rest):
            index[o].add((p, s))
    return index


def _label(graph, term):
    """Return `term`'s label in `graph`, else its CURIE."""
    return next((str(o) for p in LABELS for o in graph.objects(term, p)), None) or _curie(graph, term)
