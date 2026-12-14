"""Plain-pytest tests of the TVB-O term resolver, ``odoo-addons/tvbo/term_resolver.py``, which imports nothing from Odoo.

Run with any Python that has rdflib, werkzeug and pytest, for instance the tvbo checkout's venv: ``<tvbo>/.venv/bin/python -m pytest tests/test_term_resolver.py``. The test against the packaged ontology also needs ``tvbo`` and skips without it.
"""
import importlib.util
from pathlib import Path

import pytest
from rdflib import RDF, Graph, Literal, URIRef
from rdflib.compare import isomorphic
from rdflib.namespace import OWL, RDFS, SKOS, XSD
from werkzeug.datastructures import MIMEAccept
from werkzeug.http import parse_accept_header

_SPEC = importlib.util.spec_from_file_location("term_resolver", Path(__file__).resolve().parents[1] / "odoo-addons" / "tvbo" / "term_resolver.py")
term_resolver = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(term_resolver)

BROWSER = "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8"
CORNER = URIRef("https://w3id.org/tvbo/Corner#upper%20right")
FIXTURE = """
@prefix tvbo: <https://w3id.org/tvbo/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

tvbo:Dynamics a owl:Class ;
    rdfs:label "Dynamics" ;
    skos:definition "A system of <equations> & parameters." ;
    rdfs:seeAlso <https://example.org/dynamics> ;
    rdfs:subClassOf [ a owl:Restriction ; owl:onProperty tvbo:parameters ; owl:minCardinality "0"^^xsd:nonNegativeInteger ] .

<https://w3id.org/tvbo/JansenRit/state_variables/y0> a tvbo:StateVariable .

tvbo:Corner a owl:Class ; rdfs:label "Corner" .
<https://w3id.org/tvbo/Corner#upper%20right> a tvbo:Corner ; rdfs:label "upper right" .

tvbo:Unrelated a owl:Class ; rdfs:label "Unrelated" .

tvbo:unit a owl:DatatypeProperty ; rdfs:range [ a rdfs:Datatype ; owl:unionOf ( [ a rdfs:Datatype ; owl:oneOf ( "ms" "s" ) ] xsd:string ) ] .
"""


@pytest.fixture(scope="module")
def graph():
    return Graph().parse(data=FIXTURE, format="turtle")


def accept(header):
    """Parse `header` the way werkzeug parses ``request.accept_mimetypes``."""
    return parse_accept_header(header, MIMEAccept)


@pytest.mark.parametrize(
    ("term", "name", "media_type"),
    [
        ("Dynamics.ttl", "Dynamics", "text/turtle"),
        ("models/JansenRit.ttl", "models/JansenRit", "text/turtle"),
        ("Dynamics.jsonld", "Dynamics", "application/ld+json"),
        ("Dynamics.rdf", "Dynamics", "application/rdf+xml"),
        ("software/NetworkDynamics.jl.nt", "software/NetworkDynamics.jl", "application/n-triples"),
    ],
)
def test_suffix_names_the_format_over_accept(term, name, media_type):
    assert term_resolver.requested_format(term, accept(BROWSER)) == (name, media_type, False)


@pytest.mark.parametrize("term", ["Dynamics", "software/NetworkDynamics.jl", "tvbo.owl", "study/age"])
def test_any_other_dot_belongs_to_the_name(term):
    assert term_resolver.requested_format(term, accept("text/turtle")) == (term, "text/turtle", True)


@pytest.mark.parametrize(
    ("header", "media_type"),
    [
        (BROWSER, "text/html"),
        ("*/*", "text/html"),
        (None, "text/html"),
        ("application/json", "text/html"),
        ("text/turtle", "text/turtle"),
        ("application/ld+json", "application/ld+json"),
        ("application/rdf+xml", "application/rdf+xml"),
        ("application/n-triples", "application/n-triples"),
        ("text/turtle;q=0.5, application/ld+json", "application/ld+json"),
    ],
)
def test_accept_negotiates_the_format(header, media_type):
    assert term_resolver.requested_format("Dynamics", accept(header)) == ("Dynamics", media_type, True)


def test_content_type_declares_utf8_on_text_types_only():
    assert term_resolver.content_type("text/turtle") == "text/turtle; charset=utf-8"
    assert term_resolver.content_type("application/ld+json") == "application/ld+json"


def test_description_is_the_cbd_including_blank_nodes(graph):
    iri = term_resolver.term_iri("Dynamics")
    description = term_resolver.describe(graph, iri)
    restriction = description.value(iri, RDFS.subClassOf)
    assert len(description) == 8
    assert (restriction, OWL.onProperty, term_resolver.term_iri("parameters")) in description
    assert (term_resolver.term_iri("Unrelated"), None, None) not in description


def test_description_covers_the_terms_under_its_fragments(graph):
    description = term_resolver.describe(graph, term_resolver.term_iri("Corner"))
    assert (CORNER, RDFS.label, Literal("upper right")) in description


@pytest.mark.parametrize("name", ["NoSuchTerm", "parameters"])
def test_a_term_that_is_no_subject_has_an_empty_description(graph, name):
    assert not term_resolver.describe(graph, term_resolver.term_iri(name))


@pytest.mark.parametrize("media_type", list(term_resolver.RDF_FORMATS))
def test_every_serialisation_parses_back_to_the_description(graph, media_type):
    description = term_resolver.describe(graph, term_resolver.term_iri("Dynamics"))
    text = term_resolver.serialise(description, media_type)
    assert isomorphic(Graph().parse(data=text, format=term_resolver.RDF_FORMATS[media_type].serializer), description)


def test_turtle_binds_the_tvbo_prefix(graph):
    description = term_resolver.describe(graph, term_resolver.term_iri("Dynamics"))
    assert "@prefix tvbo: <https://w3id.org/tvbo/> ." in term_resolver.serialise(description, "text/turtle")


def test_html_view_lists_label_types_definition_rows_and_serialisations(graph):
    iri = term_resolver.term_iri("Dynamics")
    view = term_resolver.html_view(term_resolver.describe(graph, iri), iri, "Dynamics")
    (block,) = view["blocks"]
    objects = {row["predicate"]["text"]: row["object"] for row in block["rows"]}
    restriction = {row["predicate"]["text"]: row["object"] for row in objects["rdfs:subClassOf"]["rows"]}
    assert (block["label"], block["iri"], block["anchor"]) == ("Dynamics", str(iri), None)
    assert block["types"] == [{"text": "Class", "href": str(OWL.Class), "rows": None, "items": None}]
    assert block["descriptions"] == ["A system of <equations> & parameters."]
    assert objects["rdfs:seeAlso"] == {"text": "https://example.org/dynamics", "href": "https://example.org/dynamics", "rows": None, "items": None}
    assert restriction["owl:onProperty"] == {"text": "tvbo:parameters", "href": "https://w3id.org/tvbo/parameters", "rows": None, "items": None}
    assert [link["href"] for link in view["serialisations"]] == [f"/ontology/Dynamics{suffix}" for suffix in (".ttl", ".jsonld", ".rdf", ".nt")]


def _depth(node):
    """Return how many nodes deep the page nests below `node`, through rows and list members alike."""
    children = [row["object"] for row in node["rows"] or ()] + (node["items"] or [])
    return 1 + max(map(_depth, children), default=0)


def test_html_view_shows_an_rdf_list_as_its_members_in_order(graph):
    iri = term_resolver.term_iri("unit")
    (block,) = term_resolver.html_view(term_resolver.describe(graph, iri), iri, "unit")["blocks"]
    (union,) = [row["object"] for row in block["rows"] if row["predicate"]["text"] == "rdfs:range"]
    (members,) = [row["object"]["items"] for row in union["rows"] if row["predicate"]["text"] == "owl:unionOf"]
    enumeration, string = members
    (literals,) = [row["object"]["items"] for row in enumeration["rows"] if row["predicate"]["text"] == "owl:oneOf"]
    assert [literal["text"] for literal in literals] == ["ms", "s"]
    assert string == {"text": "xsd:string", "href": str(XSD.string), "rows": None, "items": None}
    assert not any(row["predicate"]["text"] in ("rdf:first", "rdf:rest") for row in union["rows"] + enumeration["rows"])


@pytest.mark.parametrize("length", [2, 200])
def test_the_length_of_an_rdf_list_adds_no_nesting(length):
    members = " ".join(f"tvbo:m{index}" for index in range(length))
    graph = Graph().parse(data=f"@prefix tvbo: <https://w3id.org/tvbo/> . @prefix owl: <http://www.w3.org/2002/07/owl#> . tvbo:Many owl:unionOf ( {members} ) .", format="turtle")
    iri = term_resolver.term_iri("Many")
    (block,) = term_resolver.html_view(term_resolver.describe(graph, iri), iri, "Many")["blocks"]
    (union,) = [row["object"] for row in block["rows"]]
    assert len(union["items"]) == length
    assert _depth(union) == 2


def test_html_view_falls_back_to_the_local_name(graph):
    iri = term_resolver.term_iri("JansenRit/state_variables/y0")
    view = term_resolver.html_view(term_resolver.describe(graph, iri), iri, "JansenRit/state_variables/y0")
    assert view["blocks"][0]["label"] == "y0"
    assert view["serialisations"][0]["href"] == "/ontology/JansenRit/state_variables/y0.ttl"


def test_serialisation_links_quote_the_name(graph):
    name = "Corner#upper%20right"
    view = term_resolver.html_view(term_resolver.describe(graph, term_resolver.term_iri(name)), CORNER, name)
    assert view["serialisations"][0]["href"] == "/ontology/Corner%23upper%2520right.ttl"


def test_html_view_puts_the_term_first_and_anchors_its_fragments(graph):
    iri = term_resolver.term_iri("Corner")
    view = term_resolver.html_view(term_resolver.describe(graph, iri), iri, "Corner")
    assert [(block["iri"], block["anchor"]) for block in view["blocks"]] == [(str(iri), None), (str(CORNER), "upper%20right")]


def test_packaged_ontology_describes_dynamics():
    pytest.importorskip("tvbo")
    iri = term_resolver.term_iri("Dynamics")
    description = term_resolver.describe(term_resolver.ontology_graph(), iri)
    assert (iri, RDF.type, OWL.Class) in description
    assert term_resolver.ontology_graph() is term_resolver.ontology_graph()


REFERENCES = """
@prefix tvbo: <https://w3id.org/tvbo/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .

tvbo:Model a owl:Class ; rdfs:label "Model" ; rdfs:isDefinedBy tvbo: ; skos:inScheme tvbo: .
tvbo:NeuralMass a owl:Class ; rdfs:label "Neural mass" ; rdfs:subClassOf tvbo:Model, owl:Thing .
tvbo:Network a owl:Class ; rdfs:label "Network" ; rdfs:subClassOf [ a owl:Restriction ; owl:onProperty tvbo:node ; owl:allValuesFrom tvbo:Model ] .
tvbo:Either a owl:Class ; owl:unionOf ( tvbo:Model tvbo:Network ) .
<https://w3id.org/tvbo/models/B> a tvbo:Model, owl:NamedIndividual ; rdfs:label "Beta" .
<https://w3id.org/tvbo/models/A> a tvbo:Model ; rdfs:label "alpha" .
""" + "\n".join(f"<https://w3id.org/tvbo/models/M{i:02d}> a tvbo:Model ." for i in range(30))


@pytest.fixture(scope="module")
def referenced():
    return Graph().parse(data=REFERENCES, format="turtle")


def test_references_group_subclasses_instances_and_owners_of_blank_nodes(referenced):
    groups = {group["heading"]: group for group in term_resolver.references(referenced, term_resolver.term_iri("Model"))}
    assert [member["text"] for member in groups["Subclasses"]["members"]] == ["Neural mass"]
    assert [member["text"] for member in groups["Value type in"]["members"]] == ["Network"]
    assert [member["href"] for member in groups["Part of the union"]["members"]] == ["https://w3id.org/tvbo/Either"]
    assert set(groups) == {"Subclasses", "Instances", "Value type in", "Part of the union"}
    assert groups["Part of the union"]["property"] == "owl:unionOf"


def test_instances_are_capped_in_label_order_and_counted_in_full(referenced):
    (instances,) = [group for group in term_resolver.references(referenced, term_resolver.term_iri("Model")) if group["heading"] == "Instances"]
    assert instances["total"] == 32
    assert len(instances["members"]) == term_resolver.REFERENCES_SHOWN
    assert [member["text"] for member in instances["members"][:2]] == ["alpha", "Beta"]
    assert instances["members"][2]["text"] == "tvbo:models/M00"
    (full,) = term_resolver.references(referenced, term_resolver.term_iri("Model"), prop=instances["property"])
    assert len(full["members"]) == 32


def test_a_term_lists_its_named_parents_without_owl_thing(referenced):
    iri = term_resolver.term_iri("NeuralMass")
    (block,) = term_resolver.html_view(term_resolver.describe(referenced, iri), iri, "NeuralMass")["blocks"]
    assert [parent["text"] for parent in block["parents"]] == ["Model"]


@pytest.mark.parametrize("path", ["ModelType#neural_mass", "models/JansenRit/parameters/A"])
def test_a_tvbo_iri_without_a_curie_reads_as_its_path(graph, path):
    assert term_resolver._node(graph, term_resolver.term_iri(path))["text"] == f"tvbo:{path}"


NAMED = """
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix tvbo: <https://w3id.org/tvbo/> .

tvbo:Dynamics a owl:Class ; rdfs:label "Dynamics" .
<https://w3id.org/tvbo/models/JansenRit> a owl:NamedIndividual, tvbo:Dynamics ;
    rdfs:label "JansenRit" ; skos:prefLabel "Jansen-Rit" ; skos:altLabel "JR", "Jansen and Rit" ;
    skos:definition "A neural mass model." ; rdfs:comment "A neural mass model." ;
    skos:exactMatch <http://purl.obolibrary.org/obo/UBERON_0000955>, <https://www.neuroml.org/x/JansenRit> ;
    skos:closeMatch tvbo:Dynamics .
"""


def test_html_view_names_a_term_for_a_reader():
    graph = Graph().parse(data=NAMED, format="turtle")
    iri = term_resolver.term_iri("models/JansenRit")
    (block,) = term_resolver.html_view(term_resolver.describe(graph, iri), iri, "models/JansenRit", graph)["blocks"]
    assert (block["label"], block["alt_labels"], block["curie"]) == ("Jansen-Rit", ["JR", "Jansen and Rit"], "tvbo:models/JansenRit")
    assert [rdf_type["text"] for rdf_type in block["types"]] == ["Dynamics"]
    assert block["descriptions"] == ["A neural mass model."]
    assert [(m["relation"], m["source"], m["text"]) for m in block["mappings"]] == [("Same as", "UBERON", "UBERON:0000955"), ("Same as", "www.neuroml.org", "JansenRit"), ("Close to", "tvbo", "Dynamics")]


@pytest.mark.parametrize(("prop", "words"), [("https://w3id.org/tvbo/clinical/usesNodeDynamics", "Uses node dynamics"), (str(SKOS.exactMatch), "Exact match"), ("https://w3id.org/tvbo/has_parameter", "Has parameter"), ("https://w3id.org/tvbo/ICD11Code", "ICD11 code")])
def test_a_property_without_a_label_is_named_by_its_local_name_in_words(prop, words):
    assert term_resolver._words(Graph(), URIRef(prop)) == words


def test_a_term_mapped_to_itself_lists_no_mapping_and_draws_no_second_box():
    graph = Graph().parse(data=NAMED + "\ntvbo:Dynamics skos:exactMatch tvbo:Dynamics .", format="turtle")
    iri = term_resolver.term_iri("Dynamics")
    (block,) = term_resolver.html_view(term_resolver.describe(graph, iri), iri, "Dynamics", graph)["blocks"]
    assert str(iri) not in [mapping["href"] for mapping in block["mappings"]]
    assert [node["id"] for node in term_resolver.neighbourhood(graph, iri, [])["nodes"]].count(str(iri)) == 1


@pytest.mark.parametrize(("noun", "plural"), [("study", "studies"), ("match", "matches"), ("parameter", "parameters"), ("software interface (sw)", "software interfaces (sw)")])
def test_a_count_names_its_terms_in_the_plural(noun, plural):
    assert term_resolver._plural(noun) == plural


def test_a_term_reached_by_two_relations_is_one_box_naming_both():
    graph = Graph().parse(data=NAMED + "\ntvbo:Dynamics rdfs:seeAlso tvbo:A ; skos:related tvbo:A .", format="turtle")
    (box,) = [node for node in term_resolver.neighbourhood(graph, term_resolver.term_iri("Dynamics"), [])["nodes"] if node["id"] == "https://w3id.org/tvbo/A"]
    assert box["relation"] == "see also, related"


def test_a_relation_named_in_several_words_counts_terms_under_its_name():
    graph = Graph().parse(data=NAMED + "\ntvbo:Dynamics rdfs:seeAlso tvbo:A, tvbo:B .", format="turtle")
    (count,) = [node for node in term_resolver.neighbourhood(graph, term_resolver.term_iri("Dynamics"), [])["nodes"] if node["kind"] == "count"]
    assert (count["text"], count["relation"]) == ("2 terms", "see also")


def test_a_term_lists_what_names_it_as_broader_under_narrower_terms():
    graph = Graph().parse(data=NAMED + "\ntvbo:A skos:broader tvbo:Dynamics .", format="turtle")
    assert "Narrower terms" in [group["heading"] for group in term_resolver.references(graph, term_resolver.term_iri("Dynamics"))]


def test_the_neighbourhood_shows_what_a_term_is_above_it_and_its_mappings_dashed_beside_it():
    graph = Graph().parse(data=NAMED, format="turtle")
    iri = term_resolver.term_iri("models/JansenRit")
    drawing = term_resolver.neighbourhood(graph, iri, term_resolver.references(graph, iri))
    centre, *nodes = drawing["nodes"]
    by_relation = {(node["relation"], node["text"]): (node, edge) for node, edge in zip(nodes, drawing["edges"])}
    assert (centre["text"], centre["kind"]) == ("Jansen-Rit", "centre")
    assert by_relation["is a, close to · tvbo", "Dynamics"][0]["y"] < centre["y"], "Dynamics is the term's type and close to it: one box above it, naming both"
    same_as, edge = by_relation["same as · UBERON", "UBERON:0000955"]
    assert edge["dashed"] and same_as["x"] > centre["x"] and same_as["href"] == "http://purl.obolibrary.org/obo/UBERON_0000955"


def test_the_neighbourhood_folds_a_large_group_into_a_count_that_links_to_its_list(referenced):
    iri = term_resolver.term_iri("Model")
    drawing = term_resolver.neighbourhood(referenced, iri, term_resolver.references(referenced, iri))
    centre, *nodes = drawing["nodes"]
    (instances,) = [node for node in nodes if node["text"] == "32 instances"]
    assert instances["kind"] == "count" and instances["href"] == "/ontology/Model?referenced-by=rdf%3Atype" and instances["y"] > centre["y"]
    (edge,) = [edge for node, edge in zip(nodes, drawing["edges"]) if node is instances]
    assert edge["y1"] > edge["y2"], "an instance points at its class, so the edge runs from the count up to the term"


def test_a_count_node_carries_its_first_members_for_the_page_to_expand(referenced):
    iri = term_resolver.term_iri("Model")
    drawing = term_resolver.neighbourhood(referenced, iri, term_resolver.references(referenced, iri))
    (instances,) = [node for node in drawing["nodes"] if node["text"] == "32 instances"]
    *members, rest = instances["members"]
    assert len(members) == term_resolver.MEMBERS_SHOWN and all(member["inward"] for member in members)
    assert (rest["text"], rest["href"]) == ("16 more", "/ontology/Model?referenced-by=rdf%3Atype"), "the list's link holds on any page the node is drawn on"
    assert members[0]["expand"] == members[0]["href"] + "?graph=json"


def test_the_neighbours_of_a_term_are_what_expanding_it_adds(referenced):
    iri = term_resolver.term_iri("Model")
    texts = {item["text"] for item in term_resolver.neighbours(referenced, iri, term_resolver.references(referenced, iri))}
    assert "32 instances" in texts


def test_a_forum_topic_names_a_term_by_its_label_definition_and_page(graph):
    assert term_resolver.about(graph, "https://w3id.org/tvbo/Dynamics") == {"iri": "https://w3id.org/tvbo/Dynamics", "label": "Dynamics", "definition": "A system of <equations> & parameters.", "url": "/ontology/Dynamics"}


@pytest.mark.parametrize("iri", ["https://w3id.org/tvbo/Nothing", "https://example.org/dynamics", "javascript:alert(1)"])
def test_a_forum_topic_links_no_iri_outside_the_ontology(graph, iri):
    assert term_resolver.about(graph, iri) is None
