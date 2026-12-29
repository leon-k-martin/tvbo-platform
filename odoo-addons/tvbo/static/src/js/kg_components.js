/**
 * TVB-O Knowledge Graph UI Components
 * Modular, reusable UI elements shared across views
 * MVP: Clean, markdown-focused display
 */

// ============================================================
// COMPONENT REGISTRY
// ============================================================
window.KGComponents = window.KGComponents || {};

/** *text* safe to place in HTML, quotes included, so it can stand in an attribute too. */
KGComponents.escapeHtml = text => String(text ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

/** The name a card or detail view gives *item*. */
KGComponents.title = item => item.title || item.name || item.label || item.id || 'Untitled';

/** *href* when it is a web address or a path on this site, so data can never place a `javascript:` link. */
KGComponents.safeHref = href => (/^(https?:\/\/|\/)/.test(String(href)) ? href : null);

/** The page an item has a shareable URL for: the one the server names for a record (its TVB-O IRI page, else ``/tvbo/kg/<type>/<id>``), or the IRI page of a TVB-O ontology term; ``null`` for a term from another ontology. */
KGComponents.pageUrl = item => item.page || (String(item.iri || '').startsWith('https://w3id.org/tvbo/') ? `/ontology/${item.iri.slice('https://w3id.org/tvbo/'.length)}` : null);

/** How the browser links a KG record: opened in place by ``/tvbo/kg?open=``. */
KGComponents.inPlace = (type, id) => `/tvbo/kg?open=${type}:${id}`;

/** *md* as HTML, its LaTeX left for MathJax. The text may be a user's, so markup in it is shown and not applied, and a link leads only to a web address, a mail address or a place on this site. */
function renderMarkdownWithMath(md) {
    if (!md || typeof md !== 'string') return '';

    const codePlaceholders = [];
    let codeIdx = 0;
    const protectCode = (text) => {
        text = text.replace(/```[\s\S]*?```/g, (m) => {
            const key = `@@CODE_BLOCK_${codeIdx++}@@`;
            codePlaceholders.push({ key, val: m });
            return key;
        });
        text = text.replace(/`[^`]*`/g, (m) => {
            const key = `@@CODE_INLINE_${codeIdx++}@@`;
            codePlaceholders.push({ key, val: m });
            return key;
        });
        return text;
    };

    const restoreCode = (html) => {
        codePlaceholders.forEach(({ key, val }) => {
            html = html.split(key).join(KGComponents.escapeHtml(val));
        });
        return html;
    };

    const mathPlaceholders = [];
    let mathIdx = 0;
    const protectMath = (text) => {
        text = text.replace(/\$\$[\s\S]*?\$\$/g, (m) => {
            const key = `@@MATH_BLOCK_${mathIdx++}@@`;
            mathPlaceholders.push({ key, val: m });
            return key;
        });
        let out = '';
        for (let i = 0; i < text.length; i++) {
            if (text[i] === '$') {
                if (text[i + 1] === '$') {
                    out += '$$';
                    i += 1;
                    continue;
                }
                let j = i + 1;
                let found = -1;
                while (j < text.length) {
                    if (text[j] === '$' && text[j - 1] !== '\\') { found = j; break; }
                    j++;
                }
                if (found !== -1) {
                    const segment = text.slice(i, found + 1);
                    const key = `@@MATH_INLINE_${mathIdx++}@@`;
                    mathPlaceholders.push({ key, val: segment });
                    out += key;
                    i = found;
                } else {
                    out += text[i];
                }
            } else {
                out += text[i];
            }
        }
        return out;
    };

    let safe = protectCode(md);
    safe = protectMath(safe).replace(/<(https?:\/\/[^\s<>"]+)>/g, '[$1]($1)').replace(/&/g, '&amp;').replace(/</g, '&lt;');

    let html = (window.marked && window.marked.parse)
        ? window.marked.parse(safe)
        : safe
            .replace(/\n\n/g, '</p><p>')
            .replace(/\n/g, '<br/>');

    html = html.replace(/ href="(?!https?:|mailto:|[/#])[^"]*"/gi, '');
    mathPlaceholders.forEach(({ key, val }) => {
        html = html.split(key).join(KGComponents.escapeHtml(val));
    });
    return restoreCode(html);
}

// ============================================================
// CARD
// ============================================================
/**
 * What a card says about an item, by one rule for every type, read from the record: the KG records it holds, the sizes of its collections, its other values, and what uses it. The explorer shows the first few.
 */
KGComponents.Card = {
    /** A longer value is for the detail view. */
    longest: 40,
    /** Who made it, which stands under the title with the year. */
    makers: ['authors', 'author', 'maintainer'],

    /** "Jansen & Rit (1995)" for a paper, "Brian Team" for a tool: the family names as a citation gives them (one, two, or the first "et al."), and the year. */
    byline(item) {
        const names = KGTypes.lines(item[this.makers.find(field => item[field])] || '').map(name => name.split(',')[0].trim());
        const who = names.length > 2 || names.includes('others') ? `${names[0]} et al.` : names.join(' & ');
        return [who, item.year > 0 && (who ? `(${item.year})` : item.year)].filter(Boolean).join(' ');
    },

    /** The item's own values as `[field, value as the detail view writes it]`, without what names it or stands in the byline. */
    values(item) {
        const said = new Set([...this.makers, 'year', 'citekey']);
        const plain = raw => raw !== 0 && raw !== item.title && KGTypes.filled(raw) && (typeof raw !== 'object' || typeof raw[0] === 'string');
        return Object.entries(item)
            .filter(([field, raw]) => (['is_a', 'requires'].includes(field) || !KGComponents.Metadata.hides(field)) && !said.has(field) && plain(raw))
            .map(([field, raw]) => [field, KGTypes.format(field, Number.isInteger(raw) || typeof raw !== 'number' ? raw : +raw.toPrecision(4))])
            .filter(([, shown]) => KGTypes.filled(shown));
    },

    /** The item's facts, `{ field, label, value }`, in groups from what tells most about it to what tells least. */
    facts(item) {
        const more = ({ count, names }) => (count > names.length ? ` +${count - names.length}` : '');
        const words = ({ names }) => names.map(name => name.replace(/_/g, ' ')).join(', ');
        const label = field => KGTypes.label(field);
        const groups = { records: [], sizes: [], parts: [], choices: [], values: [], users: [] };
        for (const [field, held] of Object.entries(item.related || {})) {
            if (held.enum) groups.choices.push({ field, label: label(field), value: words(held) });
            else if (held.type && held.names.length) groups.records.push({ field, label: label(field), value: held.names.join(', ') + more(held) + KGTypes.changes(held) });
            else if (held.many) groups.sizes.push({ field, label: label(field), value: String(held.count) });
            else if (held.names.length) groups.parts.push({ field, label: label(field), value: words(held) + more(held) });
        }
        for (const [field, shown] of this.values(item)) {
            if (field.startsWith('number_of_')) Number(shown) > 1 && groups.sizes.push({ field, label: label(field.replace('number_of_', '')), value: shown });
            else if (item[field] === true) groups.values.push({ field, value: label(field) });
            else if (!shown.href && String(shown).length <= this.longest) groups.values.push({ field, label: label(field), value: shown });
        }
        for (const [type, users] of Object.entries(item.used_by || {})) {
            if (type !== item.type && users.names.length) groups.users.push({ field: type, label: `Used by ${KGTypes.get(type).label.toLowerCase()}`, value: users.names.join(', ') + more(users) });
        }
        return Object.values(groups);
    },

    /** The facts and the first web addresses of each of *items*, all of one type. In each group a field that more of them fill comes first, and what is the same for every one of them is left out, since it tells none apart. */
    describe(items) {
        const tally = keys => keys.reduce((counts, key) => counts.set(key, (counts.get(key) || 0) + 1), new Map());
        const text = ({ label, value }) => `${label || ''} ${value}`;
        const ordered = (all, field) => {
            const filled = tally(all.flat().map(field));
            return all.map(entries => entries.toSorted((a, b) => filled.get(field(b)) - filled.get(field(a))));
        };
        const facts = items.map(item => this.facts(item));
        const groups = facts[0].map((_, i) => ordered(facts.map(of => of[i]), fact => fact.field));
        const same = tally(facts.flat(2).map(text));
        const links = ordered(items.map(item => this.values(item).filter(([, shown]) => shown.href)), ([field]) => field);
        return items.map((_, i) => ({
            facts: [...new Map(groups.flatMap(group => group[i]).filter(fact => items.length === 1 || same.get(text(fact)) < items.length).map(fact => [text(fact), fact])).values()],
            links: links[i].slice(0, 3).map(([field, { href }]) => ({ label: KGTypes.label(field), href })),
        }));
    },
};

// ============================================================
// METADATA COMPONENT
// ============================================================
/**
 * Everything the KG holds about an item, for the detail view: each field the view does not already show, then each link to other records and each record that links to this one, a KG record linked as `link(type, id)` gives it (by default a `/tvbo/kg?open=` link the browser opens in place). Labels and formats come from kg_types.js.
 */
KGComponents.Metadata = {
    /** Fields the detail view shows elsewhere, or that only the page itself uses. */
    hidden: new Set(['id', 'record_id', 'type', 'name', 'title', 'label', 'description', 'definition', 'thumbnail', 'report_url', 'equation_latex', 'related', 'used_by', 'copies', 'storid', 'tags', 'symbol', 'iri', 'is_a', 'requires', 'ontology_type', 'page', 'builder_url', 'references']),
    hides: field => KGComponents.Metadata.hidden.has(field) || field.startsWith('ontology_'),

    render(item, link = KGComponents.inPlace) {
        const esc = KGComponents.escapeHtml;
        const show = shown => {
            if (Array.isArray(shown)) return shown.map(show).join(', ');
            if (typeof shown !== 'object') return esc(shown);
            const href = KGComponents.safeHref(shown.href);
            return href ? `<a href="${esc(href)}" target="_blank" rel="noopener">${esc(shown.text)}</a>` : esc(shown.text);
        };
        const linked = summary => summary.names.map((name, i) => (summary.type ? `<a href="${esc(link(summary.type, summary.ids[i]))}">${esc(name)}</a>` : esc(name))).join(', ') + (summary.count > summary.names.length ? ` <span class="kg-metadata-more">and ${summary.count - summary.names.length} more</span>` : '');
        const rows = [];
        for (const [key, raw] of Object.entries(item)) {
            if (this.hides(key) || !KGTypes.filled(raw) || (typeof raw === 'object' && !Array.isArray(raw))) continue;
            const shown = KGTypes.format(key, raw);
            if (KGTypes.filled(shown)) rows.push([KGTypes.label(key), show(shown)]);
        }
        for (const [field, summary] of Object.entries(item.related || {})) {
            if (summary.names.length) rows.push([KGTypes.label(field), linked(summary) + esc(KGTypes.changes(summary))]);
        }
        for (const [type, summary] of Object.entries(item.used_by || {})) {
            if (summary.names.length) rows.push([`Linked from ${KGTypes.get(type).label.toLowerCase()}`, linked(summary)]);
        }
        for (const [label, node] of [['Ontology class', item.ontology_class], ['Ontology term', item.ontology_instance]]) {
            if (node?.storid) rows.push([label, linked({ names: [node.iri || node.label || node.name], ids: [node.storid], type: 'ontology', count: 1 })]);
        }
        if (!rows.length) return '';
        return `<section class="kg-metadata"><h4>Metadata</h4><dl>${rows.map(([label, html]) => `<dt>${esc(label)}</dt><dd>${html}</dd>`).join('')}</dl></section>`;
    },
};

// ============================================================
// DETAIL PANEL COMPONENT
// ============================================================
/**
 * Renders clean markdown-style detail content for any Knowledge Graph item
 * Uses renderMarkdownWithMath (above) for proper LaTeX protection
 */
KGComponents.DetailPanel = class {
    /**
     * Render detail HTML for an item
     * @param {Object} item - The item data (can be ontology or database instance)
     * @param {Object} detailData - Optional additional detail data from API
     * @returns {string} HTML string
     */
    render(item, detailData = null) {
        const data = detailData || item;
        const isOntology = item.type === 'ontology';

        let md = [];

        // Type badge inline
        const typeLabel = this.formatTypeLabel(data);
        md.push(`**${typeLabel}**`);
        md.push('');

        // Description/Definition
        const desc = data.definition || data.description || data.desc || data.summary || data.abstract;
        if (desc) {
            md.push(desc);
            md.push('');
        }

        // IRI for ontology
        if (isOntology && data.iri) {
            md.push(`**IRI:** [${data.iri}](${data.iri})`);
            md.push('');
        }

        // Parent classes
        if (data.is_a && data.is_a.length > 0) {
            md.push(`**Parent Classes:** ${data.is_a.join(', ')}`);
            md.push('');
        }

        // Coupling function
        if (data.coupling_function) {
            md.push('');
            md.push('### Coupling Function');
            const cf = data.coupling_function;
            if (cf.label) md.push(`**${cf.label}**`);
            if (cf.definition) {
                md.push('');
                md.push(`$$${cf.definition}$$`);
            }
            md.push('');
        }

        // Parameters table
        if (data.parameters && data.parameters.length > 0) {
            md.push('');
            md.push('### Parameters');
            md.push('');
            md.push('| Name | Symbol | Default | Description |');
            md.push('|------|--------|---------|-------------|');
            for (const p of data.parameters) {
                const name = p.name || p.label || '';
                const symbol = p.symbol ? `$${p.symbol}$` : '';
                const value = p.value !== undefined && p.value !== null ? p.value : '';
                const pdesc = (p.description || '').replace(/\|/g, '\\|').replace(/\n/g, ' ');
                md.push(`| ${name} | ${symbol} | ${value} | ${pdesc} |`);
            }
        }

        // State variables
        if (data.state_variables && data.state_variables.length > 0) {
            md.push('');
            md.push('### State Variables');
            md.push('');
            for (const sv of data.state_variables) {
                const label = sv.label || sv.name || '';
                const symbol = sv.symbol || '';
                const eq = sv.equation?.definition || sv.equation?.rhs || '';
                md.push(`**${label}**${symbol && symbol !== label ? ` ($${symbol}$)` : ''}`);
                if (sv.description) {
                    md.push('');
                    md.push(sv.description);
                }
                if (eq) {
                    md.push('');
                    md.push(`$$\\dot{${symbol || label}} = ${eq}$$`);
                }
                md.push('');
            }
        }

        // Ontology relationships, one line per relation and direction, each entity at the other end linked to its own detail
        if (data.relationships) {
            const rels = data.relationships;
            const centre = rels.center ? rels.center.storid : data.storid;
            const names = new Map((rels.nodes || []).map(n => [n.storid, n.label || n.name]));
            const groups = new Map();
            for (const link of rels.links || []) {
                const outgoing = link.source === centre;
                const other = outgoing ? link.target : link.source;
                if (other === centre || !names.has(other)) continue;
                const relation = (link.type || 'related to').split(/[/#:]/).pop().replace(/_/g, ' ').replace(/([a-z])([A-Z])/g, '$1 $2').toLowerCase();
                const heading = outgoing ? relation : `linked by ${relation} from`;
                if (!groups.has(heading)) groups.set(heading, new Set());
                groups.get(heading).add(`[${names.get(other)}](/tvbo/kg?open=ontology:${other})`);
            }
            if (groups.size) {
                md.push('', '### Relationships', '');
                groups.forEach((entries, heading) => md.push(`- **${heading}:** ${[...entries].join(', ')}`));
                md.push('');
            }
        }

        const markdown = md.join('\n');
        return `<div class="kg-detail-content">${renderMarkdownWithMath(markdown)}</div>`;
    }

    formatTypeLabel(data) {
        return data.ontology_type || KGTypes.get(data.type).label;
    }

    /**
     * Trigger MathJax typesetting on a container
     */
    static typeset(container) {
        if (window.MathJax && window.MathJax.typesetPromise) {
            window.MathJax.typesetPromise([container]).catch(() => {});
        }
    }
};

// ============================================================
// MODAL COMPONENT
// ============================================================
/**
 * Reusable modal dialog component
 */
KGComponents.Modal = class {
    constructor(options = {}) {
        this.id = options.id || 'kgModal';
        this.onAction = options.onAction || (() => {});
        this.element = null;
        this.isOpen = false;
    }

    /**
     * Create the modal DOM element
     */
    create() {
        if (document.getElementById(this.id)) {
            this.element = document.getElementById(this.id);
            return this;
        }

        const modal = document.createElement('div');
        modal.id = this.id;
        modal.className = 'kg-modal hidden';
        modal.dataset.tvboTheme = 'light';
        modal.innerHTML = `
            <div class="kg-modal-backdrop"></div>
            <div class="kg-modal-dialog">
                <div class="kg-modal-header">
                    <div class="kg-modal-thumb-wrap"></div>
                    <h3 class="kg-modal-title"></h3>
                    <div class="kg-modal-actions">
                        <a class="kg-modal-builder-btn kg-modal-page-btn" href="#" title="Open as a page with a link you can share" style="display:none;">
                            <svg viewBox="0 0 24 24" width="16" height="16">
                                <path fill="currentColor" d="M10.6 13.4a1 1 0 0 1 0-1.4l3-3a3 3 0 1 1 4.2 4.2l-1.5 1.5-1.4-1.4 1.5-1.5a1 1 0 0 0-1.4-1.4l-3 3a1 1 0 0 1-1.4 0ZM13.4 10.6a1 1 0 0 1 0 1.4l-3 3a3 3 0 1 1-4.2-4.2l1.5-1.5 1.4 1.4-1.5 1.5a1 1 0 0 0 1.4 1.4l3-3a1 1 0 0 1 1.4 0Z"/>
                            </svg>
                            <span>Open page</span>
                        </a>
                        <a class="kg-modal-builder-btn" href="#" title="Open in Experiment Builder" style="display:none;">
                            <svg viewBox="0 0 24 24" width="16" height="16">
                                <path fill="currentColor" d="M14,3v2h3.59l-9.83,9.83l1.41,1.41L19,6.41V10h2V3M19,19H5V5h7V3H5C3.89,3,3,3.9,3,5v14a2,2 0 0,0 2,2h14a2,2 0 0,0 2-2v-7h-2V19Z"/>
                            </svg>
                            <span>Open in Builder</span>
                        </a>
                        <button class="kg-modal-action-btn labeled" data-action="download" title="Download as YAML — load it in Python with tvbo">
                            <svg viewBox="0 0 24 24" width="18" height="18">
                                <path fill="currentColor" d="M5,20H19V18H5M19,9H15V3H9V9H5L12,16L19,9Z"/>
                            </svg>
                            <span>Download for Python</span>
                        </button>
                        <button class="kg-modal-close" aria-label="Close">
                            <svg viewBox="0 0 24 24" width="20" height="20">
                                <path fill="currentColor" d="M19,6.41L17.59,5L12,10.59L6.41,5L5,6.41L10.59,12L5,17.59L6.41,19L12,13.41L17.59,19L19,17.59L13.41,12L19,6.41Z"/>
                            </svg>
                        </button>
                    </div>
                </div>
                <div class="kg-modal-content"></div>
            </div>
        `;

        document.body.appendChild(modal);
        this.element = modal;
        this.bindEvents();

        return this;
    }

    bindEvents() {
        // Close on backdrop click
        this.element.querySelector('.kg-modal-backdrop').addEventListener('click', () => this.close());

        // Close on X button
        this.element.querySelector('.kg-modal-close').addEventListener('click', () => this.close());

        // Action buttons
        this.element.querySelectorAll('.kg-modal-action-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const action = btn.dataset.action;
                this.onAction(action, this.currentData);
            });
        });

        // Close on Escape
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && this.isOpen) this.close();
        });
    }

    /**
     * Open the modal with content
     * @param {string} title - Modal title
     * @param {string} content - HTML content
     * @param {Object} data - Original data object (for actions)
     */
    open(title, content, data = null, thumbnailUrl = null, typeInfo = null) {
        if (!this.element) this.create();

        this.currentData = data;
        this.element.querySelector('.kg-modal-title').textContent = title;

        const pageBtn = this.element.querySelector('.kg-modal-page-btn');
        const pageUrl = data && data.item && KGComponents.pageUrl(data.item);
        pageBtn.href = pageUrl || '#';
        pageBtn.style.display = pageUrl ? '' : 'none';

        const builderBtn = this.element.querySelector('.kg-modal-builder-btn:not(.kg-modal-page-btn)');  // shown only for a record it opens; set per open because the modal is reused
        if (builderBtn) {
            const builderUrl = data?.item?.builder_url;
            builderBtn.href = builderUrl || '#';
            builderBtn.style.display = builderUrl ? '' : 'none';
        }

        const thumbWrap = this.element.querySelector('.kg-modal-thumb-wrap');
        if (thumbnailUrl) {
            thumbWrap.innerHTML = `<img class="kg-modal-thumb" src="${thumbnailUrl}" alt="" onerror="this.parentElement.style.display='none'" />`;
            thumbWrap.style.display = '';
        } else if (typeInfo) {
            thumbWrap.innerHTML = `<span class="kg-modal-type-icon" style="background:${typeInfo.tint}"><i class="${typeInfo.icon}"></i></span>`;
            thumbWrap.style.display = '';
        } else {
            thumbWrap.style.display = 'none';
        }
        this.element.querySelector('.kg-modal-content').innerHTML = content;

        this.element.classList.remove('hidden');
        this.element.classList.add('show');
        this.isOpen = true;

        // Typeset math
        KGComponents.DetailPanel.typeset(this.element.querySelector('.kg-modal-content'));

        // Prevent body scroll
        document.body.style.overflow = 'hidden';
    }

    /**
     * Update modal content without closing/reopening
     * @param {string} content - New HTML content
     * @param {Object} data - Updated data object
     */
    updateContent(content, data = null) {
        if (!this.element || !this.isOpen) return;

        if (data) this.currentData = data;
        this.element.querySelector('.kg-modal-content').innerHTML = content;

        // Typeset math
        KGComponents.DetailPanel.typeset(this.element.querySelector('.kg-modal-content'));
    }

    close() {
        if (!this.element) return;

        this.element.classList.add('hidden');
        this.element.classList.remove('show');
        this.isOpen = false;
        this.currentData = null;

        document.body.style.overflow = '';
    }
};

// ============================================================
// TOOLTIP COMPONENT
// ============================================================
/**
 * Lightweight hover tooltip for graph nodes
 */
KGComponents.Tooltip = class {
    constructor() {
        this.element = null;
        this.visible = false;
    }

    create() {
        if (document.getElementById('kgTooltip')) {
            this.element = document.getElementById('kgTooltip');
            return this;
        }

        const tooltip = document.createElement('div');
        tooltip.id = 'kgTooltip';
        tooltip.className = 'kg-tooltip';
        document.body.appendChild(tooltip);
        this.element = tooltip;

        return this;
    }

    /**
     * Show tooltip at position
     * @param {Object} data - Node data
     * @param {number} x - Page X
     * @param {number} y - Page Y
     */
    show(data, x, y) {
        if (!this.element) this.create();

        const title = data.label || data.name || data.title || 'Unknown';
        const type = data.db_type || data.type || 'Class';
        const symbol = data.symbol;

        this.element.innerHTML = `
            <div class="kg-tooltip-header">
                <span class="kg-tooltip-title">${KGComponents.escapeHtml(title)}</span>
                ${symbol && symbol !== title ? `<span class="kg-tooltip-symbol">${symbol}</span>` : ''}
            </div>
            <span class="kg-tooltip-type">${this.formatType(type)}</span>
        `;

        // Position with viewport bounds check
        const rect = this.element.getBoundingClientRect();
        const padding = 10;
        let posX = x + padding;
        let posY = y - padding;

        if (posX + 200 > window.innerWidth) {
            posX = x - 200 - padding;
        }
        if (posY < 0) {
            posY = y + padding;
        }

        this.element.style.left = posX + 'px';
        this.element.style.top = posY + 'px';
        this.element.classList.add('visible');
        this.visible = true;
    }

    hide() {
        if (this.element) {
            this.element.classList.remove('visible');
            this.visible = false;
        }
    }

    formatType(type) {
        return KGTypes.get(type === 'Class' ? 'ontology' : type).label;
    }
};

console.log('🧩 KGComponents loaded');
