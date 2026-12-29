/**
 * The Knowledge Graph's types in one place: the class each stands for and how it is drawn, and how the page words a field and its value. What a card or the detail view shows of a record follows from the record itself (`KGComponents.Card`, `KGComponents.Metadata`).
 */
(function () {
    const filled = v => v !== undefined && v !== null && v !== '' && v !== false && !(Array.isArray(v) && !v.length);
    const lines = v => String(v).split('\n').map(s => s.trim()).filter(Boolean);
    /** A value an experiment's copy changes, as a card writes it: a number to four significant digits, a per-node array by its length. */
    const setting = v => {
        if (typeof v === 'number') return String(+v.toPrecision(4));
        if (typeof v === 'boolean') return v ? 'yes' : 'no';
        if (Array.isArray(v)) return `${v.length} values`;
        return v === null || v === undefined ? 'unset' : String(v);
    };
    /** What an experiment's copy of the record a link *summary* names changes from the library record, as ", with a 0.065 (library 0.1), mu 0.15 (library 0.22)", or an empty string. */
    const changes = summary => (summary?.changes?.length ? `, with ${summary.changes.map(([name, v, library]) => `${name} ${setting(v)} (library ${setting(library)})`).join(', ')}` : '');
    const doiUrl = doi => (String(doi).startsWith('http') ? doi : `https://doi.org/${doi}`);
    const pubmedUrl = pmid => `https://pubmed.ncbi.nlm.nih.gov/${pmid}/`;
    const isUrl = v => /^https?:\/\//.test(String(v));
    /** One type's entry, named as its class *cls* is: the explorer (tvbo-ui) lists it with the drawing *glyph*; *part* names its colour in the theme of tvbo-ui, which the editor draws it in as well. */
    const kgType = (cls, glyph, icon, part) => ({
        label: cls.replace(/(?<=[a-z])(?=[A-Z])/g, ' '), cls, glyph, icon, tint: `var(--tvbo-part-${part})`,
    });

    /** Each class stands behind the one the schema nests it in, in the order legends show. */
    const types = {
        study: kgType('Study', 'book', 'fa-solid fa-book-open', 'study'),
        experiment: kgType('SimulationExperiment', 'experiment', 'fa-solid fa-flask', 'experiment'),
        dynamics: kgType('Dynamics', 'wave', 'fa-solid fa-wave-square', 'dynamics'),
        network: kgType('Network', 'network', 'fa-solid fa-diagram-project', 'network'),
        coupling: kgType('Coupling', 'coupling', 'fa-solid fa-arrow-right-arrow-left', 'coupling'),
        graph_generator: kgType('GraphGenerator', 'graph', 'fa-solid fa-circle-nodes', 'generator'),
        atlas: kgType('BrainAtlas', 'atlas', 'fa-solid fa-location-dot', 'atlas'),
        integrator: kgType('Integrator', 'steps', 'fa-solid fa-gears', 'integration'),
        observation: kgType('Observation', 'wave', 'fa-solid fa-binoculars', 'observations'),
        continuation: kgType('Continuation', 'branch', 'fa-solid fa-route', 'continuations'),
        software: kgType('SimulationTool', 'screen', 'fa-solid fa-desktop', 'tool'),
        ontology: kgType('OntologyTerm', 'term', 'fa-solid fa-graduation-cap', 'term'),
    };
    const fallback = kgType('Item', 'term', 'fa-solid fa-tag', 'tool');

    /** Field labels the detail view writes differently from the field's name. */
    const fieldLabels = { cse: 'Common subexpression elimination', ds: 'Initial step size', bothside: 'Both directions', dims: 'Axes', citations: 'References', kind: 'Type', doi: 'DOI', pmid: 'PMID', url: 'URL', issn: 'ISSN', isbn: 'ISBN', iri: 'IRI', number: 'Issue', venue: 'Published in', voi: 'Variables of interest' };
    /** How the detail view writes a field that needs more than its value: the text, `{ href, text }` for a link, or nothing to leave it out. */
    const fieldFormats = {
        year: v => (v > 0 ? String(v) : null),
        doi: v => ({ href: doiUrl(v), text: v }),
        pmid: v => ({ href: pubmedUrl(v), text: v }),
        citations: v => v,
    };
    const plain = v => {
        if (typeof v === 'boolean') return v ? 'Yes' : 'No';
        if (Array.isArray(v)) return [...new Set(v)].join(', ');
        return isUrl(v) ? { href: v, text: v } : lines(v).join('; ');
    };

    window.KGTypes = {
        types,
        /** The entry for *typeName*, or a neutral one for a type this file does not list. */
        get: typeName => types[String(typeName || '').toLowerCase()] || fallback,
        /** Whether *v* holds something worth showing. */
        filled,
        /** The entries of a multi-line text field, one per line. */
        lines,
        /** What an experiment's copy changes, as the text that follows the copy's name. */
        changes,
        /** The detail view's label for the field *key*: "number_of_nodes" reads "Number of nodes". */
        label: key => fieldLabels[key] || key.replace(/_/g, ' ').replace(/([a-z])([A-Z])/g, '$1 $2').toLowerCase().replace(/^./, c => c.toUpperCase()),
        /** The detail view's rendering of the field *key* holding *v*: text, `{ href, text }`, or nothing. */
        format: (key, v) => (fieldFormats[key] || plain)(v),
    };
})();
