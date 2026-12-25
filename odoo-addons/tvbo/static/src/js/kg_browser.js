/**
 * TVB-O Knowledge Graph Browser
 * API-powered faceted search interface
 */

// Ensure KGComponents is available
if (typeof window.KGComponents === 'undefined') {
    console.error('KGComponents not loaded! Make sure kg_components.js is loaded before kg_browser.js');
    window.KGComponents = {};
}

const NARROW_SCREEN = '(max-width: 720px)'; // the width at which kg_browser.css puts the filters above the results
const FEW_VALUES = 5; // a filter shows this many values at once
const BROWSED_VALUES = 10; // a longer list is searched, not unfolded
const ISO_DATE = /^\d{4}-\d{2}-\d{2}$/;
const CHEVRON = '<svg class="facet-chevron" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 6 6 6-6 6"/></svg>';

class KnowledgeGraphBrowser {
    constructor() {
        console.log('🏗️ KnowledgeGraphBrowser constructor called');
        this.originalData = [];
        this.schema = null;
        this.classSchemas = null; // Class schemas from Pydantic models
        this.facets = []; // the filter panel: see buildFacet
        this.currentQuery = '';
        this.lastResultIndices = [];
        this.currentSort = 'relevance';
        this.currentModalItem = null;
        this.searchIndex = new Map();
        this.currentView = 'list'; // 'list' or 'graph'
        this.graphViz = null;

        // Initialize modular components (with fallbacks)
        if (window.KGComponents.DetailPanel) {
            this.detailPanel = new KGComponents.DetailPanel();
        }
        if (window.KGComponents.Modal) {
            this.modal = new KGComponents.Modal({
                id: 'kgDetailModal',
                onAction: (action, data) => this.handleModalAction(action, data)
            });
            this.modal.create();
        }

        this.init();
    }

    async init() {
        try {
            console.log('📡 Fetching data from API...');
            await this.loadData();
            console.log('📚 Building search index...');
            this.searchIndex = this.buildSearchIndex();
            console.log('✅ Search index built:', this.searchIndex.size, 'tokens');
            this.facets = this.schema.facets.map(facet => this.buildFacet(facet.field, facet.label, this.originalData.keys(), facet.type));
            document.getElementById('facetsSidebar')?.replaceChildren(...this.facets.map(facet => this.renderFacet(facet)));
            // The header search's query is read before setupEventListeners, whose hero input shows this.currentQuery.
            const urlParams = new URLSearchParams(window.location.search);
            const queryFromUrl = urlParams.get('q');
            if (queryFromUrl) {
                console.log('🔗 Found search query in URL:', queryFromUrl);
                this.currentQuery = queryFromUrl;
            }

            console.log('🎧 Setting up event listeners...');
            this.setupEventListeners();

            console.log('🔍 Performing initial search...');
            this.search();

            const openFromUrl = urlParams.get('open');
            if (openFromUrl) this.openFromUrl(openFromUrl);

            // Check URL hash for view state
            this.initViewFromHash();

            console.log('✅ Browser initialized successfully');
        } catch (error) {
            console.error('❌ Error initializing browser:', error);
            this.showError('Failed to load data. Please try refreshing the page.');
        }
    }

    async loadData() {
        // Fetch schema, class schemas, and data in parallel
        const [schemaResponse, classSchemaResponse, dataResponse] = await Promise.all([
            fetch('/tvbo/api/kg/schema'),
            fetch('/tvbo/api/kg/schema/classes'),
            fetch('/tvbo/api/kg/data'),
        ]);

        if (!schemaResponse.ok) throw new Error('Failed to fetch schema');
        this.schema = await schemaResponse.json();
        console.log('📊 Schema loaded:', this.schema);

        if (classSchemaResponse.ok) {
            this.classSchemas = await classSchemaResponse.json();
            console.log('🏛️ Class schemas loaded:', Object.keys(this.classSchemas));
        } else {
            console.warn('⚠️ Class schemas not available, property filters disabled');
            this.classSchemas = {};
        }

        if (!dataResponse.ok) throw new Error('Failed to fetch data');
        this.originalData = await dataResponse.json();
        console.log('📦 Data loaded:', this.originalData.length, 'items');

        if (this.originalData.length === 0) {
            console.warn('⚠️ No data returned from API');
        }
    }

    showError(message) {
        const resultsGrid = document.getElementById('resultsGrid');
        if (resultsGrid) {
            resultsGrid.innerHTML = `
                <div class="no-results">
                    <div style="font-size: 4rem; margin-bottom: 20px;">⚠️</div>
                    <h3>Error</h3>
                    <p>${message}</p>
                </div>
            `;
        }
        const perfInfo = document.getElementById('performanceInfo');
        if (perfInfo) {
            perfInfo.textContent = 'Error loading data';
        }
    }

    buildSearchIndex() {
        console.log('Building search index for', this.originalData.length, 'items');
        const index = new Map();
        this.originalData.forEach((item, idx) => {
            const searchText = this.schema.searchableFields
                .map(field => {
                    const value = item[field];
                    if (value === undefined || value === null) {
                        return '';
                    }
                    if (Array.isArray(value)) {
                        return value.join(' ');
                    }
                    return String(value);
                })
                .join(' ')
                .toLowerCase();
            const tokens = searchText.split(/\s+/).filter(token => token.length > 0);
            tokens.forEach(token => {
                if (!index.has(token)) {
                    index.set(token, new Set());
                }
                index.get(token).add(idx);
            });
        });
        console.log('Search index created with', index.size, 'unique tokens');
        return index;
    }

    /**
     * A filter over the records *indices*: the *field*, its *label*, the kind of its values, the widget that shows it, how many records are `missing` a value, and one option per value holding the records that have it.
     *
     * An option of the class filter holds that class's own filters in `facets`, built the same way. A range has its ends in `from` and `to`, null for an open end, and checks the options between them. Numbers and dates run from the lowest up, Yes comes before No, and text runs from the most common value down.
     */
    buildFacet(field, label, indices, type) {
        const byValue = new Map();
        let missing = 0;
        for (const idx of indices) {
            const values = this.readValues(this.originalData[idx][field], type);
            if (!values.length) missing += 1;
            for (const value of values) {
                if (!byValue.has(value)) byValue.set(value, { value, label: type === 'boolean' ? KGTypes.format(field, value) : this.shortLink(String(value)), items: new Set(), facets: [], checked: false });
                byValue.get(value).items.add(idx);
            }
        }
        const options = [...byValue.values()];
        const kind = options.every(option => ISO_DATE.test(option.value)) ? 'date' : type;
        const ascending = (a, b) => (a.value < b.value ? -1 : 1);
        options.sort({ number: ascending, date: ascending, boolean: (a, b) => b.value - a.value }[kind] || ((a, b) => b.items.size - a.items.size));
        if (field === 'type') {
            options.forEach(option => {
                option.type = KGTypes.get(option.value);
                option.label = option.type.label;
                option.facets = this.buildClassFacets(option);
            });
        }
        return { field, label, kind, options, missing, widget: this.pickWidget(kind, options), from: null, to: null };
    }

    /** The values a record gives in a field of the schema type *type*: a number stored as 0 counts as not given, because the platform reads an empty number field as 0, and a text of several lines is a list with one value per line. */
    readValues(raw, type) {
        const values = [raw ?? []].flat();
        if (type === 'boolean') return values;
        return type === 'number' ? values.filter(Boolean) : values.flatMap(KGTypes.lines);
    }

    /**
     * The widget for a property, from the *kind* of its values and the values found (*options*), or null for no filter. The property's name plays no part, and the first rule that fits decides:
     *
     * - Fewer than two different values: no filter.
     * - Yes or no: one choice between Any, Yes and No.
     * - Numbers or dates with more than five different values: a range with two fields and a slider that stops at each value found; once it is set, records without a value are left out, and the panel says how many.
     * - Values that group the records, at least two records to a value on average: checkboxes, numbers and dates from the lowest up, text from the most common value down. Six values are all shown; of more, the first five, with the rest behind an "N more" button up to ten values and found by a text field beyond ten.
     * - Everything else, such as names, identifiers, addresses and free text: no filter, the search covers it.
     */
    pickWidget(kind, options) {
        if (options.length < 2) return null;
        if (kind === 'boolean') return 'choice';
        if (['number', 'date'].includes(kind) && options.length > FEW_VALUES) return 'range';
        return options.reduce((n, option) => n + option.items.size, 0) >= 2 * options.length ? 'checkboxes' : null;
    }

    /** The filters of one class: its properties that get a widget, without those the general filters cover and the platform's record number. */
    buildClassFacets({ value, items }) {
        const elsewhere = new Set([...this.schema.facets.map(facet => facet.field), 'record_id']);
        return Object.entries(this.classSchemas[value]?.properties || {})
            .filter(([field]) => !elsewhere.has(field))
            .map(([field, { type }]) => this.buildFacet(field, KGTypes.label(field), items, type))
            .filter(facet => facet.widget);
    }

    /** A web address as its last part, so two files of one repository read differently; any other text as it is. */
    shortLink(text) {
        return /^https?:\/\/\S+$/.test(text) ? text.split('/').filter(Boolean).pop() : text;
    }

    setupEventListeners() {
        let searchTimeout;
        const searchBox = document.getElementById('searchBox');
        const searchForm = document.getElementById('globalSearchForm');
        const heroInput = document.getElementById('kgHeroSearchInput');
        const heroForm = document.getElementById('kgHeroSearchForm');
        const heroClear = document.getElementById('kgHeroSearchClear');

        // Initialise hero input from currentQuery (set from URL ?q=)
        if (heroInput && this.currentQuery) {
            heroInput.value = this.currentQuery;
            if (heroForm) heroForm.classList.add('has-value');
        }

        if (heroInput) {
            heroInput.addEventListener('input', (e) => {
                clearTimeout(searchTimeout);
                searchTimeout = setTimeout(() => this.setQuery(e.target.value), 150);
            });
        }
        if (heroForm) {
            heroForm.addEventListener('submit', (e) => {
                e.preventDefault();
                if (heroInput) this.setQuery(heroInput.value);
            });
        }
        if (heroClear) {
            heroClear.addEventListener('click', () => this.setQuery(''));
        }

        // Prevent form submission on KG browser page - use live search instead
        if (searchForm) {
            searchForm.addEventListener('submit', (e) => {
                e.preventDefault();
                if (searchBox) this.setQuery(searchBox.value);
            });
        }

        if (searchBox) {
            searchBox.addEventListener('input', (e) => {
                clearTimeout(searchTimeout);
                searchTimeout = setTimeout(() => this.setQuery(e.target.value), 150);
            });
        }

        document.addEventListener('click', (e) => {
            const openLink = e.target.closest('a[href^="/tvbo/kg?open="]');
            if (openLink) {
                // A link to another item opens it in place and becomes a history step, so Back returns to the previous one.
                e.preventDefault();
                history.pushState(null, '', openLink.getAttribute('href'));
                this.openFromUrl(new URL(openLink.href).searchParams.get('open'));
            } else if (e.target.closest('.result-card')) {
                const card = e.target.closest('.result-card');
                const idxRaw = card?.dataset?.idx;
                const idx = parseInt(idxRaw);
                if (!isNaN(idx)) {
                    const item = this.originalData[idx];
                    this.openModal(item);
                }
            }
        });
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && e.target.classList?.contains('result-card')) e.target.click();
        });

        const clearBtn = document.getElementById('clearFilters');
        if (clearBtn) {
            clearBtn.addEventListener('click', () => {
                this.clearAllFilters();
            });
        }

        const sortSel = document.getElementById('sortSelect');
        if (sortSel) {
            sortSel.addEventListener('change', () => {
                this.currentSort = sortSel.value || 'relevance';
                const items = this.lastResultIndices.map(idx => this.originalData[idx]);
                this.renderResults(items);
            });
        }

        // Note: Modal events are handled by KGComponents.Modal

        // View toggle handlers
        const listViewBtn = document.getElementById('listViewBtn');
        const graphViewBtn = document.getElementById('graphViewBtn');

        if (listViewBtn) {
            listViewBtn.addEventListener('click', () => this.switchView('list'));
        }
        if (graphViewBtn) {
            graphViewBtn.addEventListener('click', () => this.switchView('graph'));
        }

        // Listen for hash changes (browser back/forward)
        window.addEventListener('hashchange', () => this.initViewFromHash());
        window.addEventListener('popstate', () => {
            const ref = new URLSearchParams(location.search).get('open');
            if (ref) this.openFromUrl(ref);
            else if (this.modal) this.modal.close();
        });
    }

    /**
     * Initialize view based on URL hash
     */
    initViewFromHash() {
        const hash = window.location.hash.replace('#', '');
        if (hash === 'graph') {
            this.switchView('graph', false); // false = don't update hash again
        } else if (hash === 'list' || !hash) {
            this.switchView('list', false);
        }
    }

    async switchView(view, updateHash = true) {
        this.currentView = view;

        // Update URL hash for bookmarkability
        if (updateHash) {
            history.replaceState(null, '', `#${view}`);
        }

        const resultsGrid = document.getElementById('resultsGrid');
        const graphContainer = document.getElementById('graphContainer');
        const listViewBtn = document.getElementById('listViewBtn');
        const graphViewBtn = document.getElementById('graphViewBtn');

        if (view === 'list') {
            resultsGrid?.classList.remove('hidden');
            graphContainer?.classList.add('hidden');
            listViewBtn?.classList.add('active');
            graphViewBtn?.classList.remove('active');

            // Cleanup graph
            if (this.graphViz) {
                this.graphViz.destroy();
                this.graphViz = null;
            }
        } else {
            resultsGrid?.classList.add('hidden');
            graphContainer?.classList.remove('hidden');
            listViewBtn?.classList.remove('active');
            graphViewBtn?.classList.add('active');

            // Initialize graph visualization with current filters
            if (window.KnowledgeGraphVisualization) {
                this.graphViz = new window.KnowledgeGraphVisualization();
                // Pass filtered item IDs to the graph (null = show all)
                this.graphViz.setFilteredItems(this.isFiltered() ? this.getFilteredItemIds() : null);
                await this.graphViz.init();
            }
        }
    }

    /**
     * Get the IDs of currently filtered items (for graph filtering)
     */
    getFilteredItemIds() {
        return this.lastResultIndices.map(idx => {
            const item = this.originalData[idx];
            return {
                id: item.id,
                type: item.type,
                storid: item.storid
            };
        });
    }

    /** Whether a search text or a filter narrows the records. */
    isFiltered() {
        return Boolean(this.currentQuery) || this.facets.some(this.isSet);
    }

    /** Whether *facet* narrows the records: it has a checked value or a range, which may hold no value at all. */
    isSet(facet) {
        return facet.from !== null || facet.to !== null || facet.options.some(option => option.checked);
    }

    /** Search for *value* and show it in both search fields. */
    setQuery(value) {
        this.currentQuery = value;
        ['searchBox', 'kgHeroSearchInput'].forEach(id => {
            const input = document.getElementById(id);
            if (input && input.value !== value) input.value = value;
        });
        document.getElementById('kgHeroSearchForm')?.classList.toggle('has-value', Boolean(value));
        this.search();
    }

    /** Set *option* and show or hide the filters nested under it; an option that is cleared clears those too. */
    setOption(option, checked) {
        option.checked = checked;
        option.setOpen?.(checked);
        if (!checked) this.clearFacets(option.facets);
    }

    /** Set the range of *facet*; an end at or past the outermost value is open. */
    setRange(facet, from, to) {
        facet.from = from > facet.options[0].value ? from : null;
        facet.to = to < facet.options.at(-1).value ? to : null;
        const set = facet.from !== null || facet.to !== null;
        facet.options.forEach(option => {
            option.checked = set && (facet.from === null || option.value >= facet.from) && (facet.to === null || option.value <= facet.to);
        });
    }

    clearFacets(facets) {
        facets.forEach(facet => {
            facet.from = facet.to = null;
            facet.options.forEach(option => this.setOption(option, false));
            facet.find?.('');
        });
    }

    /** Search again after *facet* was set; a filter nested under the option *parent* checks that option too. */
    applyFacet(facet, parent) {
        if (parent && this.isSet(facet)) parent.checked = true;
        this.search();
    }

    clearAllFilters() {
        this.clearFacets(this.facets);
        this.setQuery('');
    }

    /** Whether the record *idx* passes *facets*, leaving out the filter *except*: one checked value of each filter is enough, and the filters nested under a value narrow only the records with that value. */
    matches(idx, facets, except = null) {
        return facets.every(facet => facet === except || !this.isSet(facet) || facet.options.some(option => option.checked && option.items.has(idx) && this.matches(idx, option.facets)));
    }

    search() {
        const startTime = performance.now();
        let results = new Set();

        // Text search
        if (this.currentQuery && this.currentQuery.length > 0) {
            const query = this.currentQuery.toLowerCase();
            const tokens = query.split(/\s+/).filter(token => token.length > 0);

            if (tokens.length === 0) {
                results = new Set(this.originalData.map((_, idx) => idx));
            } else {
                tokens.forEach((token, tokenIdx) => {
                    const matching = new Set();
                    this.searchIndex.forEach((indices, indexToken) => {
                        if (indexToken.includes(token)) {
                            indices.forEach(idx => matching.add(idx));
                        }
                    });

                    if (tokenIdx === 0) {
                        results = matching;
                    } else {
                        results = new Set([...results].filter(idx => matching.has(idx)));
                    }
                });
            }
        } else {
            results = new Set(this.originalData.map((_, idx) => idx));
        }

        this.updateFacets(this.facets, results);
        results = new Set([...results].filter(idx => this.matches(idx, this.facets)));

        const resultItems = [...results].map(idx => this.originalData[idx]);
        this.lastResultIndices = [...results];

        const endTime = performance.now();
        const searchTime = (endTime - startTime).toFixed(2);

        this.renderResults(resultItems);

        // Update graph if it's currently visible
        if (this.currentView === 'graph' && this.graphViz) {
            this.graphViz.setFilteredItems(this.isFiltered() ? this.getFilteredItemIds() : null);
            this.graphViz.applyFilters();
        }

        const perfInfo = document.getElementById('performanceInfo');
        if (perfInfo) {
            perfInfo.textContent = `Found ${resultItems.length} results in ${searchTime}ms`;
        }
    }

    /** Let *button* open and close a part of the panel through *show*, and return the function that sets it. */
    disclose(button, open, show) {
        const setOpen = value => {
            button.setAttribute('aria-expanded', value);
            show(value);
        };
        button.addEventListener('click', () => setOpen(button.getAttribute('aria-expanded') !== 'true'));
        setOpen(open);
        return setOpen;
    }

    /** The panel's element for *facet*: a header that folds it and its widget; *parent* is the option it is nested under. */
    renderFacet(facet, parent = null) {
        const group = document.createElement('div');
        group.className = 'facet-group';
        group.setAttribute('role', 'group');
        group.setAttribute('aria-label', parent ? `${parent.label}: ${facet.label}` : facet.label);
        group.innerHTML = `
            <button type="button" class="facet-header"><span class="facet-title">${KGComponents.escapeHtml(facet.label)}</span><span class="facet-summary"></span>${CHEVRON}</button>
            <div class="facet-content"></div>
        `;
        const [header, content] = group.children;
        facet.summary = header.querySelector('.facet-summary');
        this.disclose(header, Boolean(parent) || !window.matchMedia(NARROW_SCREEN).matches, open => { content.hidden = !open; });
        if (facet.widget === 'range') this.renderRange(facet, parent, content);
        else if (facet.widget === 'choice') this.renderChoice(facet, parent, content);
        else this.renderCheckboxes(facet, parent, content);
        return group;
    }

    /** Fill *content* with a row per option of *facet*; under an option *parent*, a long list is cut to its first values and the rest is behind a button or found by text. */
    renderCheckboxes(facet, parent, content) {
        const list = document.createElement('ul');
        list.className = 'facet-list';
        list.setAttribute('role', 'list');
        list.append(...facet.options.map(option => this.renderOption(option, facet, parent)));
        content.append(list);

        const extra = parent ? [...list.children].slice(FEW_VALUES) : [];
        if (extra.length < 2) return;
        extra.forEach(row => row.classList.add('facet-extra'));
        if (facet.options.length > BROWSED_VALUES) {
            this.renderFind(facet, list);
            return;
        }
        const more = document.createElement('button');
        more.type = 'button';
        more.className = 'facet-more';
        more.innerHTML = `${extra.length} more ${CHEVRON}`;
        this.disclose(more, false, open => list.classList.toggle('is-cut', !open));
        content.append(more);
    }

    /** Put a text field above *list* that shows every value of *facet* holding the text, and the first values when it is empty; a checked value stays listed. */
    renderFind(facet, list) {
        const input = document.createElement('input');
        input.type = 'search';
        input.className = 'facet-field';
        input.placeholder = `Find in ${facet.options.length} values`;
        input.setAttribute('aria-label', input.placeholder);
        const note = document.createElement('p');
        note.className = 'facet-note';
        note.setAttribute('role', 'status');
        facet.find = (text = input.value) => {
            const query = text.trim().toLowerCase();
            const hits = facet.options.filter(option => String(option.value).toLowerCase().includes(query));
            input.value = text;
            list.classList.toggle('is-cut', !query);
            facet.options.forEach(option => { option.row.parentElement.hidden = !hits.includes(option) && !option.checked; });
            note.textContent = hits.length ? '' : 'No value matches.';
        };
        input.addEventListener('input', () => facet.find());
        facet.find();
        list.before(input);
        list.after(note);
    }

    /** Fill *content* with one choice between Any and each option of *facet*. */
    renderChoice(facet, parent, content) {
        const choices = document.createElement('div');
        choices.className = 'facet-choices';
        const inputs = [{ label: 'Any' }, ...facet.options].map(option => {
            const choice = document.createElement('label');
            choice.className = 'facet-choice';
            choice.innerHTML = `<input type="radio">${option.label}<span class="facet-count"></span>`;
            const input = choice.firstElementChild;
            input.name = `${parent.label}: ${facet.label}`;
            input.addEventListener('change', () => {
                facet.options.forEach(other => this.setOption(other, other === option));
                this.applyFacet(facet, parent);
            });
            Object.assign(option, { row: choice, input, count: choice.lastElementChild });
            choices.append(choice);
            return input;
        });
        facet.refresh = () => { inputs[0].checked = !this.isSet(facet); };
        content.append(choices);
    }

    /** Fill *content* with the range of *facet*: a field for each end, a slider with one stop per value found, so a few very large values leave the small ones reachable, and how many records a range leaves out. */
    renderRange(facet, parent, content) {
        const { options, missing } = facet;
        const last = options.length - 1;
        const attributes = `type="${facet.kind}" step="any" min="${options[0].value}" max="${options[last].value}"`;
        content.innerHTML = `
            <div class="facet-ends">
                <label>From<input class="facet-field" ${attributes}></label>
                <label>To<input class="facet-field" ${attributes}></label>
            </div>
            <div class="facet-slider">
                <input type="range" max="${last}" aria-label="From">
                <input type="range" max="${last}" aria-label="To">
            </div>
            ${missing ? `<p class="facet-note">A range leaves out the ${missing} with no value.</p>` : ''}
        `;
        const fields = [...content.querySelectorAll('.facet-field')];
        const slider = content.querySelector('.facet-slider');
        const [low, high] = slider.children;
        const read = field => (facet.kind === 'number' && field.value ? Number(field.value) : field.value || null);
        let edited = null; // a date field loses document.activeElement between its parts, but gets no blur

        facet.refresh = () => {
            const ends = [facet.from ?? options[0].value, facet.to ?? options[last].value];
            fields.forEach((field, i) => {
                if (field !== edited) field.value = ends[i];
                field.classList.toggle('is-set', [facet.from, facet.to][i] !== null);
            });
            const stops = [options.findIndex(option => option.value >= ends[0]), options.findLastIndex(option => option.value <= ends[1])];
            low.value = stops[0] < 0 ? last : stops[0];
            high.value = Math.max(stops[1], 0);
            [low, high].forEach((input, i) => input.setAttribute('aria-valuetext', ends[i]));
            low.style.zIndex = low.value > last / 2 ? 2 : 1; // two thumbs on the last stop leave the lower one on top, so it can move back
            slider.classList.toggle('is-set', this.isSet(facet));
            slider.style.setProperty('--low', low.value / last);
            slider.style.setProperty('--high', high.value / last);
        };
        fields.forEach((field, i) => {
            field.addEventListener('change', () => {
                this.setRange(facet, i ? facet.from : read(field), i ? read(field) : facet.to);
                this.applyFacet(facet, parent);
            });
            field.addEventListener('focus', () => { edited = field; });
            field.addEventListener('blur', event => {
                edited = null;
                if (fields.includes(event.relatedTarget)) return;
                if (facet.from !== null && facet.to !== null && facet.from > facet.to) {
                    this.setRange(facet, facet.to, facet.from);
                    this.search();
                }
                facet.refresh();
            });
        });
        [low, high].forEach(input => {
            input.addEventListener('input', () => {
                input.value = input === low ? Math.min(low.value, high.value) : Math.max(low.value, high.value);
                const { value } = options[input.value];
                this.setRange(facet, input === low ? value : facet.from, input === low ? facet.to : value);
                facet.refresh();
            });
            input.addEventListener('change', () => this.applyFacet(facet, parent));
        });
    }

    /** The row of *option*: checkbox, type icon if it is a class, label and count, and the filters nested under it behind a button. */
    renderOption(option, facet, parent) {
        const row = document.createElement('li');
        const label = KGComponents.escapeHtml(option.label).replace(/_/g, '_<wbr>');
        const icon = option.type ? `<span class="facet-type-icon" style="--kg-accent:${option.type.color}"><i class="${option.type.icon}" aria-hidden="true"></i></span>` : '';
        row.innerHTML = `
            <div class="facet-row">
                <label class="facet-item"><input type="checkbox" class="facet-checkbox">${icon}<span class="facet-label" title="${KGComponents.escapeHtml(option.type ? option.label : option.value)}">${label}</span><span class="facet-count"></span></label>
            </div>
        `;
        option.row = row.firstElementChild;
        option.input = row.querySelector('input');
        option.count = row.querySelector('.facet-count');
        option.input.addEventListener('change', () => {
            this.setOption(option, option.input.checked);
            this.applyFacet(facet, parent);
        });
        if (option.facets.length) {
            const nested = document.createElement('div');
            nested.className = 'facet-nested';
            nested.append(...option.facets.map(facet => this.renderFacet(facet, option)));
            const expand = document.createElement('button');
            expand.type = 'button';
            expand.className = 'facet-expand';
            expand.setAttribute('aria-label', `Filters for ${option.label}`);
            expand.innerHTML = CHEVRON;
            option.setOpen = this.disclose(expand, false, open => { nested.hidden = !open; });
            option.row.append(expand);
            row.append(nested);
        }
        return row;
    }

    /** Show the state of *facets* and, on each option, how many of the records *found* it gives with the other filters as they are; a range shows its ends instead. */
    updateFacets(facets, found) {
        facets.forEach(facet => {
            facet.refresh?.();
            facet.find?.();
            facet.summary.textContent = this.summarise(facet);
            if (facet.widget === 'range') return;
            facet.options.forEach(option => {
                const count = [...option.items].filter(idx => found.has(idx) && this.matches(idx, facets, facet) && this.matches(idx, option.facets)).length;
                option.count.textContent = count;
                option.input.checked = option.checked;
                option.input.indeterminate = option.checked && option.facets.some(this.isSet);
                option.row.classList.toggle('active', option.checked);
                option.row.classList.toggle('dimmed', !count);
                this.updateFacets(option.facets, found);
            });
        });
    }

    /** What *facet* is set to, for its folded header. */
    summarise(facet) {
        const { widget, options, from, to } = facet;
        if (!this.isSet(facet)) return 'Any';
        if (widget !== 'range') return options.filter(option => option.checked).map(option => option.label).join(', ');
        if (to === null) return `From ${from}`;
        return from === null ? `Up to ${to}` : `${from} to ${to}`;
    }

    renderResults(items) {
        const resultsGrid = document.getElementById('resultsGrid');
        const resultsCount = document.getElementById('resultsCount');

        if (resultsCount) {
            resultsCount.textContent = `${items.length} result${items.length !== 1 ? 's' : ''}`;
        }

        if (!resultsGrid) return;

        if (items.length === 0) {
            resultsGrid.innerHTML = `
                <div class="no-results">
                    <div style="font-size: 4rem; margin-bottom: 20px;">🔍</div>
                    <h3>No items found</h3>
                    <p>Try adjusting your filters or search terms</p>
                </div>
            `;
            return;
        }

        const cards = items.map((item, i) => ({ item, idx: this.lastResultIndices[i] }));
        if (this.currentSort === 'az' || this.currentSort === 'za') {
            const title = card => String(KGComponents.title(card.item) || '').toLowerCase();
            const direction = this.currentSort === 'az' ? 1 : -1;
            cards.sort((a, b) => direction * title(a).localeCompare(title(b)));
        }

        resultsGrid.innerHTML = cards.map(({ item, idx }) => KGComponents.Card.render(item, idx)).join('');

        // Typeset LaTeX equations in cards
        if (window.MathJax && window.MathJax.typesetPromise) {
            window.MathJax.typesetPromise([resultsGrid]).catch(() => {});
        }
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

    async openModal(item) {
        this.currentModalItem = item;
        const title = KGComponents.title(item);

        // Show modal IMMEDIATELY with loading placeholder
        const entry = KGTypes.get(item.type);
        const builderUrl = (entry.builder && item.id != null)
            ? `/tvbo/configurator?${entry.builder}=${encodeURIComponent(item.id)}`
            : null;
        const metadata = KGComponents.Metadata.render(item);
        if (this.modal) {
            this.modal.open(title, `<div class="kg-detail-content"><p style="color:#a0aec0">Loading report...</p></div>${metadata}`, { item, detailData: null, builderUrl }, item.thumbnail || null, entry);
        }

        // Strategy: try pre-rendered report first, fall back to detail API
        if (item.report_url) {
            try {
                const controller = new AbortController();
                const timeoutId = setTimeout(() => controller.abort(), 5000);
                const resp = await fetch(item.report_url, { signal: controller.signal });
                clearTimeout(timeoutId);

                if (resp.ok && this.currentModalItem === item) {
                    const reportMd = await resp.text();
                    const reportHtml = typeof renderMarkdownWithMath === 'function'
                        ? renderMarkdownWithMath(reportMd)
                        : (typeof marked !== 'undefined' ? marked.parse(reportMd) : reportMd);
                    const content = `<div class="kg-detail-content"><div class="model-report">${reportHtml}</div></div>${metadata}`;
                    if (this.modal && this.modal.isOpen) {
                        this.modal.updateContent(content, { item });
                        // Typeset math
                        const el = document.getElementById('modalContent') || document.querySelector('.modal-content');
                        if (el && window.MathJax && window.MathJax.typesetPromise) {
                            window.MathJax.typesetPromise([el]).catch(() => {});
                        }
                    }
                    return;
                }
            } catch (e) {
                // Fall through to detail API
            }
        }

        // Fall back to detail API
        const isOntology = item.type === 'ontology';
        try {
            let url = null;
            if (isOntology && item.storid) {
                url = `/tvbo/api/kg/ontology/node/${item.storid}`;
            } else if (item.id) {
                const routeAliases = {
                    model: 'dynamics',
                };
                const route = routeAliases[item.type] || item.type;
                if (route) {
                    url = `/tvbo/api/kg/${route}/${item.id}`;
                }
            }

            if (url) {
                const controller = new AbortController();
                const timeoutId = setTimeout(() => controller.abort(), 8000);
                const resp = await fetch(url, { signal: controller.signal });
                clearTimeout(timeoutId);

                if (resp.ok && this.currentModalItem === item) {
                    const detailData = await resp.json();
                    if (this.modal && this.modal.isOpen) {
                        this.modal.updateContent(this.detailPanel.render(item, detailData) + metadata, { item, detailData });
                    }
                    return;
                }
            }
        } catch (e) {
            console.warn('Detail API failed for', item.type, item.id, e);
        }

        // Fallback: show item properties directly
        if (this.currentModalItem === item && this.modal && this.modal.isOpen) {
            this.modal.updateContent(this.detailPanel.render(item, null) + metadata, { item, detailData: null });
        }
    }

    handleModalAction(action, data) {
        if (action === 'download' && data) {
            this.downloadItem(data.item);
        }
    }

    closeModal() {
        if (this.modal) {
            this.modal.close();
        }
        this.currentModalItem = null;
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

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    console.log('🎬 DOM ready, initializing Knowledge Graph Browser...');
    window.kgBrowser = new KnowledgeGraphBrowser();
});
