/**
 * The Knowledge Graph page: hands the explorer of tvbo-ui the records of the KG API and shows what is this page's own, the graph view, the detail of a record and the addresses `?q=`, `?class=`, `?open=` and `#graph`. The filters, the sort order and the cards are the explorer's.
 */

const TYPING_MS = 150;

/** The plain values of *item* by field, for the filters: a number stored as 0 counts as not given, because the platform reads an empty number field as 0, and a text of several lines is a list with one value per line. A link to values of an enumeration, such as the model type, counts as a field of its own. */
function propertiesOf(item) {
    const properties = {};
    for (const [field, raw] of Object.entries(item)) {
        if (KGComponents.Metadata.hides(field)) continue;
        const values = [raw ?? []].flat().flatMap(value => (typeof value === 'string' ? KGTypes.lines(value) : value)).filter(value => typeof value === 'boolean' || (typeof value === 'number' ? value !== 0 : typeof value === 'string'));
        if (values.length) properties[field] = values;
    }
    for (const [field, linked] of Object.entries(item.related || {})) if (linked.enum) properties[field] = linked.names;
    return properties;
}

/** *item* as the explorer lists it, with the *facts* and *links* of its card. */
function refOf(item, { facts, links }) {
    const label = String(KGComponents.title(item));
    return {
        id: item.type === 'ontology' ? item.storid : item.id,
        label,
        cls: KGTypes.get(item.type).cls,
        source: 'platform',
        item,
        byline: KGComponents.Card.byline(item) || undefined,
        image: item.thumbnail || undefined,
        equation: item.equation_latex?.includes('\\begin') ? undefined : item.equation_latex, // a system of equations is too tall for a card
        description: [item.description, item.definition, item.ontology_instance?.description].find(text => text && text !== label),
        facts,
        links: [...links, ...(item.builder_url ? [{ label: 'Open in Experiment Builder', href: item.builder_url }] : [])],
        properties: propertiesOf(item),
        words: [item.name, item.label, item.title, item.symbol, item.acronym, item.iri, item.type].filter(Boolean).join(' '),
    };
}

/** All *items* as the explorer lists them. */
function refsOf(items) {
    return Object.values(Object.groupBy(items, item => item.type)).flatMap(alike => {
        const cards = KGComponents.Card.describe(alike);
        return alike.map((item, i) => refOf(item, cards[i]));
    });
}

class KnowledgeGraphBrowser {
    constructor(explorer) {
        this.explorer = explorer;
        this.originalData = [];
        this.listed = { refs: [], narrowed: false };
        this.graphViz = null;
        this.currentModalItem = null;
        this.detailPanel = new KGComponents.DetailPanel();
        this.modal = new KGComponents.Modal({ id: 'kgDetailModal', onAction: (action, data) => action === 'download' && this.downloadItem(data.item) });
        this.modal.create();
        this.listen();
        this.start();
    }

    /** Gives the explorer its records, then opens what the address names. */
    async start() {
        const address = new URLSearchParams(location.search);
        const entries = Object.values(KGTypes.types);
        this.explorer.looks = Object.fromEntries(entries.map(({ cls, tint, glyph }) => [cls, { tint, glyph }]));
        this.explorer.cls = KGTypes.types[address.get('class')]?.cls ?? null;
        this.setQuery(address.get('q') || '');
        const loaded = this.load();
        this.explorer.host = { search: async () => refsOf(await loaded) };
        this.showView(location.hash === '#graph');
        await loaded.catch(() => {});
        if (address.get('open')) this.openFromUrl(address.get('open'));
    }

    async load() {
        const answer = await fetch('/tvbo/api/kg/data');
        if (!answer.ok) throw new Error('The records could not be loaded. Reload the page to try again.');
        this.originalData = await answer.json();
        return this.originalData;
    }

    /** Search for *value* and show it in both search fields. */
    setQuery(value) {
        this.explorer.query = value.trim();
        this.showQuery(value);
    }

    showQuery(value) {
        for (const input of document.querySelectorAll('#kgHeroSearchInput, #searchBox')) if (input.value.trim() !== value.trim()) input.value = value;
        document.getElementById('kgHeroSearchForm').classList.toggle('has-value', Boolean(value));
    }

    listen() {
        let typing;
        for (const [form, input] of [['kgHeroSearchForm', 'kgHeroSearchInput'], ['globalSearchForm', 'searchBox']].map(ids => ids.map(id => document.getElementById(id)))) {
            input?.addEventListener('input', () => {
                clearTimeout(typing);
                typing = setTimeout(() => this.setQuery(input.value), TYPING_MS);
            });
            form?.addEventListener('submit', event => {
                event.preventDefault();
                this.setQuery(input.value);
            });
        }
        document.getElementById('kgHeroSearchClear').addEventListener('click', () => this.setQuery(''));

        this.explorer.addEventListener('tvbo-listed', ({ detail }) => {
            if (!detail.query && this.listed.query) this.showQuery('');
            this.listed = detail;
            this.graphViz?.setFilteredItems(this.listedItems());
            this.graphViz?.applyFilters();
        });
        this.explorer.addEventListener('tvbo-inspect', event => {
            event.preventDefault();
            this.openModal(event.detail.ref.item);
        });

        document.addEventListener('click', event => {
            const link = event.target.closest('a[href^="/tvbo/kg?open="]');
            if (!link) return;
            event.preventDefault();
            history.pushState(null, '', link.getAttribute('href'));  // a step of its own, so Back returns to the previous item
            this.openFromUrl(new URL(link.href).searchParams.get('open'));
        });
        window.addEventListener('popstate', () => {
            const named = new URLSearchParams(location.search).get('open');
            if (named) this.openFromUrl(named);
            else this.modal.close();
        });

        for (const button of document.querySelectorAll('.view-btn')) {
            button.addEventListener('click', () => {
                history.replaceState(null, '', `#${button.value}`);
                this.showView(button.value === 'graph');
            });
        }
        window.addEventListener('hashchange', () => this.showView(location.hash === '#graph'));
    }

    /** The records the search and the filters leave, or null when nothing narrows them, which the graph reads as all. */
    listedItems() {
        return this.listed.narrowed ? this.listed.refs.map(ref => ref.item) : null;
    }

    async showView(asGraph) {
        this.explorer.elsewhere = asGraph;
        for (const button of document.querySelectorAll('.view-btn')) {
            const active = (button.value === 'graph') === asGraph;
            button.classList.toggle('active', active);
            button.setAttribute('aria-pressed', active);
        }
        this.graphViz?.destroy();
        this.graphViz = asGraph ? new KnowledgeGraphVisualization() : null;
        if (!asGraph) return;
        await this.explorer.updateComplete;
        this.graphViz.setFilteredItems(this.listedItems());
        await this.graphViz.init();
    }

    /**
     * Open the detail of the ``kind:id`` the URL names: a record's type and id (an experiment's copy of a library record opens that record), ``ontology`` and a storid, or ``iri`` and an ontology term's IRI (a term page links back this way), fetching an ontology node the list does not hold.
     */
    async openFromUrl(ref) {
        let [kind, ...rest] = ref.split(':');
        let id = rest.join(':');
        if (kind === 'iri') {
            const resp = await fetch(`/tvbo/api/kg/ontology/by-iri?iri=${encodeURIComponent(id)}`);
            if (!resp.ok) return;
            [kind, id] = ['ontology', String((await resp.json()).storid)];
        }
        const isOntology = kind === 'ontology';
        let item = this.originalData.find(it => it.type === kind && (isOntology ? String(it.storid) === id : [it.id, ...(it.copies || [])].map(String).includes(id)));
        if (!item && isOntology) {
            const resp = await fetch(`/tvbo/api/kg/ontology/node/${encodeURIComponent(id)}`);
            if (resp.ok) item = await resp.json();
        }
        if (item) this.openModal(item);
    }

    /** Show the detail of *item*: its metadata at once, and its report, else what the detail API holds, when it arrives. */
    async openModal(item) {
        this.currentModalItem = item;
        const metadata = KGComponents.Metadata.render(item);
        this.modal.open(KGComponents.title(item), `<div class="kg-detail-content"><p class="kg-detail-wait">Loading report…</p></div>${metadata}`, { item }, item.thumbnail || null, KGTypes.get(item.type));
        const content = (await this.reportOf(item)) ?? this.detailPanel.render(item, await this.detailOf(item));
        if (this.currentModalItem === item && this.modal.isOpen) this.modal.updateContent(content + metadata, { item });
    }

    async reportOf(item) {
        const answer = item.report_url && (await fetch(item.report_url, { signal: AbortSignal.timeout(5000) }).catch(() => null));
        return answer?.ok ? `<div class="kg-detail-content"><div class="model-report">${renderMarkdownWithMath(await answer.text())}</div></div>` : null;
    }

    async detailOf(item) {
        const url = item.type === 'ontology' ? `/tvbo/api/kg/ontology/node/${item.storid}` : `/tvbo/api/kg/${item.type}/${item.id}`;
        const answer = await fetch(url, { signal: AbortSignal.timeout(8000) }).catch(() => null);
        return answer?.ok ? answer.json() : null;
    }

    downloadItem(item) {
        if (!item) return;
        if (item.type !== 'ontology') {
            window.location.href = `/tvbo/kg/${item.type}/${item.id}/yaml`; // the record as tvbo loads it, checked against the schema
            return;
        }
        const { related, used_by, copies, ...record } = item; // the page's own link summaries are not part of the record
        const yaml = this.objectToYAML(record);
        const filename = (item.title || item.name || 'item').replace(/\s+/g, '_') + '.yaml';
        const blob = new Blob([yaml], { type: 'text/yaml' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    }

    objectToYAML(obj, indent = 0) {
        const pad = '  '.repeat(indent);
        let yaml = '';

        Object.entries(obj).forEach(([key, value]) => {
            if (value === undefined || value === null) return;

            yaml += `${pad}${key}:`;

            if (Array.isArray(value)) {
                yaml += '\n';
                value.forEach(item => {
                    if (typeof item === 'object') {
                        yaml += `${pad}- ${this.objectToYAML(item, indent + 1).trim()}\n`;
                    } else {
                        yaml += `${pad}- ${item}\n`;
                    }
                });
            } else if (typeof value === 'object') {
                yaml += '\n' + this.objectToYAML(value, indent + 1);
            } else {
                yaml += ` ${value}\n`;
            }
        });

        return yaml;
    }
}

window.kgBrowser = new KnowledgeGraphBrowser(document.querySelector('tvbo-explorer'));
