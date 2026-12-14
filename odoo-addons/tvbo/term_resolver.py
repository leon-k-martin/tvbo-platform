# -*- coding: utf-8 -*-
"""Resolve TVB-O term IRIs to their descriptions, with no Odoo dependency.

``https://w3id.org/tvbo/<term>`` answers 303 with ``/ontology/<term>``, which :mod:`.controllers.ontology` serves from the functions here. A term's description is its Concise Bounded Description in the ontology shipped with the installed ``tvbo`` package, together with that of every ``<term>#<fragment>`` IRI, because a client strips the fragment before it dereferences a hash IRI such as ``MarkType#band``.
"""

import collections
import functools
import importlib.resources
import re
from typing import NamedTuple
from urllib.parse import quote, urldefrag, urlencode, urlsplit

from rdflib import OWL, RDF, RDFS, BNode, Graph, Literal, URIRef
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
LABELS = (SKOS.prefLabel, RDFS.label)
DESCRIPTIONS = (SKOS.definition, DCTERMS.description, RDFS.comment)
MAPPINGS = {SKOS.exactMatch: "Same as", SKOS.closeMatch: "Close to", SKOS.broadMatch: "Broader than this", SKOS.narrowMatch: "Narrower than this", SKOS.relatedMatch: "Related to"}
"""The SKOS mapping properties, worded for a reader, which the page lists as the term's place in other vocabularies."""
UNREFERENCING = (RDFS.isDefinedBy, SKOS.inScheme)
"""Properties that say where a term is defined rather than relate it to another term, left out of "Referenced by"."""
REFERENCE_HEADINGS = {RDFS.subClassOf: "Subclasses", RDF.type: "Instances", OWL.allValuesFrom: "Value type in", OWL.someValuesFrom: "Required value type in", RDFS.range: "Range of", RDFS.domain: "Domain of", OWL.unionOf: "Part of the union", OWL.oneOf: "One of the values of", SKOS.broader: "Narrower terms", SKOS.narrower: "Broader terms"}
"""How a "Referenced by" group is headed, worded from the term's side; any other property is named in words."""
HIERARCHY = (RDFS.subClassOf, RDF.type)
"""The properties whose groups place the term in the ontology rather than say what uses it."""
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


def html_view(description, iri, name, graph=None):
    """Return the QWeb values of the page for the term `name`.

    ``blocks`` holds one entry per IRI the description is about, `iri` first, and ``serialisations`` links this term's four RDF forms under ``/ontology/``. The terms a block names in words (its types, parents and mappings) take their labels from `graph`, the whole ontology, and default to the description's own.
    """
    subjects = sorted({s for s in description.subjects() if isinstance(s, URIRef)}, key=lambda s: (s != iri, s))
    return {
        "blocks": [_block(description, subject, description if graph is None else graph) for subject in subjects],
        "serialisations": [
            {"media_type": media_type, "title": rdf_format.title, "suffix": rdf_format.suffix, "href": "/ontology/" + quote(name + rdf_format.suffix)}
            for media_type, rdf_format in RDF_FORMATS.items()
        ],
    }


def _block(graph, subject, labels):
    """Return what the page shows of `subject`: its anchor, label, other names, CURIE, IRI, types and parents (by their labels in `labels`, else in words; ``owl:NamedIndividual`` and ``owl:Thing`` left out), its distinct descriptions, its mappings to other vocabularies (by label, else by their ID there) and its predicate/object rows."""
    def named(term, fallback=lambda term: _words(labels, term)):
        return {**_node(graph, term), "text": next((str(o) for p in LABELS for o in labels.objects(term, p)), None) or fallback(term)}

    return {
        "anchor": urldefrag(subject).fragment or None,
        "label": next((str(o) for p in LABELS for o in graph.objects(subject, p)), re.split("[/#]", subject)[-1]),
        "alt_labels": sorted({str(o) for o in graph.objects(subject, SKOS.altLabel)}),
        "curie": _curie(graph, subject),
        "iri": str(subject),
        "types": [named(o) for o in graph.objects(subject, RDF.type) if o != OWL.NamedIndividual],
        "parents": [named(o) for o in sorted(graph.objects(subject, RDFS.subClassOf)) if isinstance(o, URIRef) and o != OWL.Thing],
        "descriptions": list(dict.fromkeys(str(o) for p in DESCRIPTIONS for o in graph.objects(subject, p))),
        "mappings": [{**named(o, _local_id), "relation": relation, "source": _source(graph, o)} for prop, relation in MAPPINGS.items() for o in sorted(graph.objects(subject, prop)) if isinstance(o, URIRef) and o != subject],
        "rows": _rows(graph, subject),
    }


def _local_id(iri):
    """Return the ID `iri` has in its own vocabulary: ``UBERON:0000955`` for an OBO term, else the part after its last ``#`` or ``/``."""
    local = re.split("[/#]", iri.rstrip("/"))[-1]
    return local.replace("_", ":", 1) if "/obo/" in urlsplit(iri).path else local


def _source(graph, iri):
    """Return the vocabulary `iri` belongs to, as a reader names it: the ID space of an OBO term (``UBERON``), the prefix of a CURIE, else the host."""
    path = urlsplit(iri).path
    if "/obo/" in path:
        return path.rsplit("/", 1)[-1].split("_")[0]
    curie = _curie(graph, iri)
    return curie.split(":", 1)[0] if curie != str(iri) else urlsplit(iri).hostname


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

    One group per property, worded from `iri`'s side (:data:`REFERENCE_HEADINGS`, else the property's name in words) and marked ``hierarchy`` for the subclasses and instances, which come first, each with its ``total``, its first :data:`REFERENCES_SHOWN` members in label order, the CURIE that names it and the query (``full_list``) of the page that lists every member. With `prop`, a property's CURIE, only that group is returned, with every member.
    """
    found = collections.defaultdict(set)
    for predicate, subject in _referrers(graph).get(iri, ()):
        found[predicate].add(subject)
    groups = []
    for predicate, subjects in found.items():
        curie = _curie(graph, predicate)
        if prop is not None and curie != prop:
            continue
        members = _varied(sorted(subjects, key=lambda s: _label(graph, s).casefold()), graph)
        groups.append({
            "heading": REFERENCE_HEADINGS.get(predicate) or _words(graph, predicate),
            "relation": _relation(graph, predicate),
            "noun": _kind(graph, members),
            "hierarchy": predicate in HIERARCHY,
            "property": curie,
            "full_list": "?" + urlencode({"referenced-by": curie}),
            "total": len(members),
            "members": [{**_node(graph, s), "text": _label(graph, s)} for s in (members if prop is not None else members[:REFERENCES_SHOWN])],
        })
    return sorted(groups, key=lambda g: (not g["hierarchy"], g["heading"]))


def _kind(graph, members):
    """Return what `members` are, in the plural and in words, from the type they all share ("studies", "simulation experiments"), else "terms"."""
    types = {frozenset(t for t in graph.objects(member, RDF.type) if isinstance(t, URIRef) and not str(t).startswith(VOCABULARY_TYPES)) for member in members}
    shared = frozenset.intersection(*types) if types else frozenset()
    if len(shared) != 1:
        return "terms"
    return _plural(_in_sentence(_words(graph, next(iter(shared)))))


def _varied(members, graph):
    """Return `members` in label order with the first of each name ahead of its repeats, so a sample of a class's instances names 25 different parameters rather than 25 parameters called ``a``."""
    seen = set()
    first, repeats = [], []
    for member in members:
        name = _label(graph, member).split(" (")[0].casefold()
        (repeats if name in seen else first).append(member)
        seen.add(name)
    return first + repeats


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


def _words(graph, term):
    """Return `term` named in words, sentence case with its acronyms kept: its label, else its local name split at its capitals (``clinical:usesNodeDynamics`` reads "Uses node dynamics", ``owl:Class`` "Class", "SKOS Concept" "SKOS concept")."""
    label = next((str(o) for p in LABELS for o in graph.objects(term, p)), None) or re.split("[/#:]", _curie(graph, term))[-1]
    words = " ".join(word if len(word) > 1 and word.isupper() else word.lower() for word in re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", label.replace("_", " ")).split())
    return words[:1].upper() + words[1:]


def _in_sentence(words):
    """Return `words` as they read inside a sentence: the first letter in lower case unless the first word is an acronym."""
    first = words.split(" ", 1)[0]
    return words if len(first) > 1 and first.isupper() else words[:1].lower() + words[1:]


def _plural(noun):
    """Return `noun` in the plural, with a note in brackets after it kept: "studies", "matches", "software interfaces (sw)"."""
    word, bracket, note = noun.partition(" (")
    return re.sub(r"(?<=[^aeiou])y$", "ie", word) + ("es" if re.search(r"(s|x|ch|sh)$", word) else "s") + bracket + note


def _label(graph, term):
    """Return `term`'s label in `graph`, else its CURIE."""
    return next((str(o) for p in LABELS for o in graph.objects(term, p)), None) or _curie(graph, term)


RELATIONS = {RDF.type: "is a", RDFS.subClassOf: "subclass of", OWL.allValuesFrom: "values from", OWL.someValuesFrom: "some values from", RDFS.range: "has range", RDFS.domain: "has domain"}
"""How an edge of the neighbourhood graph names the hierarchy properties; any other property is named in words."""
GRAPH_WIDTH, NODE_HEIGHT = 640, 38
SIDE_X = 108
"""The centre of a box beside the term: far enough out that the widest side box (24 characters) clears the widest centre box (22) by 14 px."""
GRAPH_SIDES = {"up": 4, "down": 4, "left": 4, "right": 4}
"""How many nodes each side of the neighbourhood graph holds before the rest fold into one "more" node."""
STATEMENT_SIDES = {"up": 4, "down": 0, "left": 10, "right": 10}
"""The same for the drawing of a term's own statements, which has nothing below it and room for more beside it."""
MEMBERS_SHOWN = 16
"""How many of the terms a count node stands for it carries, for the page to show when a reader expands it."""
VOCABULARY_TYPES = (str(OWL), str(RDFS), str(RDF))


def _relation(graph, prop):
    """Return the property `prop` as an edge label: :data:`RELATIONS`, else its name in words, lower case."""
    return RELATIONS.get(prop) or _in_sentence(_words(graph, prop))


def neighbourhood(graph, iri, groups, statements=False, title=None):
    """Return the drawing of `iri` among the terms around it, for the term page: what it is above it, what is under it below, what it points at on the right and, unless `statements`, what points at it on the left.

    `groups` are the term's :func:`references`; `title` names the centre as the page does. With `statements`, the drawing is the term's own statements to other terms instead, and nothing that points at it. Every node carries what the page needs to grow the graph from it (see :func:`_sides`). Positions are in a box ``GRAPH_WIDTH`` wide and as tall as the sides in use.
    """
    label = title or next((str(o) for p in LABELS for o in graph.objects(iri, p)), None) or _local_id(iri)
    return _layout(str(iri), label, _sides(graph, iri, groups, statements))


def neighbours(graph, iri, groups):
    """Return the nodes around `iri` as :func:`neighbourhood` draws them, without positions: what the page adds to its graph when a reader expands `iri`."""
    return [item for items in _sides(graph, iri, groups).values() for item in items]


def _sides(graph, iri, groups, statements=False):
    """Return the nodes around `iri` by side of the drawing.

    A relation with more terms than it shows one by one is one node that counts them, carries the first :data:`MEMBERS_SHOWN` as ``members`` and links to their list on `iri`'s page, so the link holds wherever the node is drawn; a side with more nodes than its limit ends in a "more" node whose ``members`` are the nodes it folds. A TVB-O term's node carries ``expand``, the address of its own nodes (``?graph=json`` on its page). Each node has an ``id``: the IRI of the term it stands for, else one made from `iri` and the relation, so the same term met again from another node is one node. A statement of `iri` about itself, such as a mapping to itself, draws nothing.
    """
    iri = URIRef(iri)
    page = _page(iri)
    sides = {side: [] for side in GRAPH_SIDES}
    outgoing = collections.defaultdict(list)
    for predicate, value in sorted(graph.predicate_objects(iri)):
        if predicate not in UNREFERENCING and value not in (OWL.NamedIndividual, OWL.Thing, iri) and not isinstance(value, Literal) and (statements or isinstance(value, URIRef)):
            outgoing[predicate].append(value)
    for predicate, values in sorted(outgoing.items(), key=lambda item: (item[0] not in MAPPINGS, -len(item[1]), item[0])):
        if predicate in HIERARCHY:
            named = [value for value in values if isinstance(value, URIRef) and not str(value).startswith(VOCABULARY_TYPES)]
            _add(graph, iri, sides["up"], _relation(graph, predicate), named, f"{page}#statements")
            if statements and len(named) < len(values):
                _add(graph, iri, sides["right"], _relation(graph, predicate), [value for value in values if value not in named], f"{page}#statements")
        else:
            side = "right" if predicate in MAPPINGS or not statements or len(sides["right"]) <= len(sides["left"]) else "left"
            _add(graph, iri, sides[side], MAPPINGS.get(predicate, "").lower() or _relation(graph, predicate), values, f"{page}#statements", dashed=predicate in MAPPINGS, each=3 if statements or predicate in MAPPINGS else 1, sourced=predicate in MAPPINGS)
    for group in groups if not statements else ():
        side = sides["down" if group["hierarchy"] else "left"]
        members = [URIRef(member["href"]) for member in group["members"] if member["href"] != str(iri)]
        _add(graph, iri, side, group["relation"], members, page + group["full_list"], total=group["total"], inward=True, counted=group["heading"].lower() if group["hierarchy"] else group["noun"], each=3 if group["hierarchy"] else 1)
    _once(sides)
    for side, limit in (STATEMENT_SIDES if statements else GRAPH_SIDES).items():
        if len(sides[side]) > limit:
            rest = sides[side][limit - 1:]
            more = f"{page}#statements" if statements else f"{page}#relations"
            sides[side][limit - 1:] = [{"id": f"{iri}|more|{side}", "relation": "", "text": f"{len(rest)} more relations", "title": f"{len(rest)} more relations", "href": more, "kind": "count", "dashed": False, "inward": side in ("down", "left") and not statements, "expand": None, "members": rest}]
    return sides


def _once(sides):
    """Keep one node per ``id`` across `sides`, the first, naming every relation that reached it ("surrogate of, has db xref"), since the page draws one box per id."""
    first = {}
    for items in sides.values():
        for item in list(items):
            kept = first.setdefault(item["id"], item)
            if kept is not item:
                kept["relation"] = ", ".join(relation for relation in (kept["relation"], item["relation"]) if relation)
                items.remove(item)


def _add(graph, iri, side, relation, values, more_href, total=None, dashed=False, inward=False, counted=None, each=3, sourced=False):
    """Append the nodes for `values`, related to `iri` by `relation`, to `side`: one per value up to `each` of them, else one node that counts them as `counted` (by default the relation's noun, "12 parameters" for "has parameter"), with ``total`` when the values are a sample, links to `more_href` and carries the first values as ``members``. A `sourced` relation, a mapping, also names the vocabulary of each value."""
    total = total or len(values)
    nodes = [_item(graph, relation, value, dashed, inward, sourced) for value in values[:MEMBERS_SHOWN]]
    if total <= each:
        side.extend(nodes)
        return
    if total > len(nodes):
        nodes.append({"id": f"{iri}|{relation}|{inward}|rest", "relation": "", "text": f"{total - len(nodes):,} more", "title": f"{total - len(nodes):,} more, listed on their own page", "href": more_href, "kind": "count", "dashed": dashed, "inward": inward, "expand": None, "members": []})
    word = re.sub(r"^(has|is|uses?|in) ", "", relation)
    noun = counted or ("terms" if " " in word else word if word.endswith("s") else _plural(word))
    named = (not counted and noun == "terms") or (counted and inward and counted not in ("instances", "subclasses"))
    side.append({"id": f"{iri}|{relation}|{inward}", "relation": relation if named else "", "text": f"{total:,} {noun}", "title": f"{total:,} terms: {relation}", "href": more_href, "kind": "count", "dashed": dashed, "inward": inward, "expand": None, "members": nodes})


def _item(graph, relation, value, dashed, inward, sourced):
    """Return the node for `value`, related by `relation`: a term, a term of another vocabulary, or an anonymous class written out under All statements."""
    if isinstance(value, BNode):
        return {"id": f"_:{value}", "relation": relation, "text": "anonymous class", "title": "A restriction or list, written out under All statements", "href": "#statements", "kind": "count", "dashed": dashed, "inward": inward, "expand": None, "members": []}
    text = next((str(o) for p in LABELS for o in graph.objects(value, p)), None) or (_local_id(value) if not value.startswith(TERM_BASE) else _words(graph, value))
    term = value.startswith(TERM_BASE)
    return {"id": str(value), "relation": f"{relation} · {_source(graph, value)}" if sourced else relation, "text": text, "title": f"{text} ({value})", "href": _page(value), "kind": "term" if term else "external", "dashed": dashed, "inward": inward, "expand": f"{_page(value)}?graph=json" if term and not urldefrag(value).fragment else None, "members": []}


def _page(iri):
    """Return where a link to `iri` goes: a TVB-O term's page on this site, any other IRI itself."""
    return "/ontology/" + iri.removeprefix(TERM_BASE) if iri.startswith(TERM_BASE) else str(iri)


def about(graph, iri):
    """Return the TVB-O term `iri` as a forum topic names it: its IRI, label, first definition and page; ``None`` for an IRI outside TVB-O or one `graph` says nothing about."""
    iri = URIRef(iri)
    if not iri.startswith(TERM_BASE) or (iri, None, None) not in graph:
        return None
    return {"iri": str(iri), "label": _label(graph, iri), "definition": next((str(o) for p in DESCRIPTIONS for o in graph.objects(iri, p)), None), "url": _page(str(iri))}


def _layout(centre_id, label, sides):
    """Place the centre and the nodes of each side and draw an edge from the centre's border to each node's. A node names its relation on a first, smaller line, so the edges need no labels; the box is as tall as the sides in use."""
    band = NODE_HEIGHT + 56
    middle = max(NODE_HEIGHT + 24, (NODE_HEIGHT + 14) * max(len(sides["left"]), len(sides["right"])))
    width, height = GRAPH_WIDTH, (band if sides["up"] else 12) + middle + (band if sides["down"] else 12)
    cx, cy = width / 2, (band if sides["up"] else 12) + middle / 2
    centre = {**_box(label, "", cx, cy, 22, "centre"), "id": centre_id, "expand": None, "members": [], "inward": False}
    nodes, edges = [centre], []
    for side, items in sides.items():
        for i, item in enumerate(items):
            if side in ("up", "down"):
                x, y, chars = width * (i + 1) / (len(items) + 1), NODE_HEIGHT / 2 + 6 if side == "up" else height - NODE_HEIGHT / 2 - 6, 18
            else:
                x, y, chars = SIDE_X if side == "left" else width - SIDE_X, cy + (i - (len(items) - 1) / 2) * (NODE_HEIGHT + 14), 24
            node = {**item, **_box(item["text"], item["relation"], x, y, chars, item["kind"]), "href": item["href"], "title": item["title"]}
            nodes.append(node)
            edges.append({**_edge(centre, node, item), "source": item["id"] if item["inward"] else centre_id, "target": centre_id if item["inward"] else item["id"]})
    return {"width": width, "height": round(height), "nodes": nodes, "edges": edges}


def _box(text, relation, x, y, chars, kind):
    """Return a node at (`x`, `y`) showing `text`, cut to `chars` characters, under its `relation` in smaller type, and wide enough for both."""
    shown = text if len(text) <= chars else text[: chars - 1] + "…"
    relation = relation if len(relation) <= chars + 4 else relation[: chars + 3] + "…"
    return {"x": x, "y": y, "w": max(7.6 * len(shown), 6.6 * len(relation)) + 22, "h": NODE_HEIGHT, "text": shown, "relation": relation, "kind": kind, "href": None, "title": text}


def _edge(centre, node, item):
    """Return the edge between `centre` and `node`, cut at both boxes' borders and pointing at the centre when `item` points at the term."""
    dx, dy = node["x"] - centre["x"], node["y"] - centre["y"]

    def exit_point(box, sign):
        scale = min(box["w"] / 2 / abs(dx) if dx else float("inf"), box["h"] / 2 / abs(dy) if dy else float("inf"))
        return box["x"] + sign * dx * scale, box["y"] + sign * dy * scale

    (x1, y1), (x2, y2) = exit_point(centre, 1), exit_point(node, -1)
    if item["inward"]:
        (x1, y1), (x2, y2) = (x2, y2), (x1, y1)
    return {"x1": round(x1, 1), "y1": round(y1, 1), "x2": round(x2, 1), "y2": round(y2, 1), "dashed": item["dashed"]}
