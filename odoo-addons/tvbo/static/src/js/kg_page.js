/**
 * The record section of a card page (``/ontology/<path>`` or ``/tvbo/kg/<type>/<id>``): draws the knowledge-graph item the server embeds as JSON in ``#kg-item``'s ``data-item`` as the browser's modal draws it (its type, its report and its metadata), with each linked record opening its own page. Needs kg_types.js and kg_components.js, and marked and MathJax for the report.
 */
(() => {
    const embedded = document.getElementById('kg-item');
    if (!embedded) return;
    const item = JSON.parse(embedded.dataset.item);
    const entry = KGTypes.get(item.type);
    document.getElementById('kg-type').textContent = entry.label;
    /** The report's bold labels ("**State Equations**") as headings in sentence case, without its own title and description, which the page shows above it; its references as a reference list; each table cell labelled with its column, so a narrow screen can stack a row. */
    const asSections = container => {
        const sentenceCase = text => text.replace(/(?!^)\b([A-Z])([a-z]+)\b/g, (word, first, rest) => first.toLowerCase() + rest);
        for (const label of [...container.querySelectorAll(':scope > p')].filter(p => p.childNodes.length === 1 && p.firstElementChild?.tagName === 'STRONG')) {
            const heading = document.createElement('h2');
            heading.textContent = sentenceCase(label.textContent.trim());
            label.replaceWith(heading);
        }
        const first = container.firstElementChild;
        if (first?.tagName === 'H2' && [item.name, item.title].includes(first.textContent.trim())) {
            while (first.nextElementSibling && first.nextElementSibling.tagName === 'P') first.nextElementSibling.remove();
            first.remove();
        }
        const references = [...container.querySelectorAll(':scope > h2')].find(heading => heading.textContent === 'References');
        if (references?.nextElementSibling?.tagName === 'UL') references.nextElementSibling.classList.add('tvbo-references');
        for (const table of container.querySelectorAll('table')) {
            const columns = [...table.querySelectorAll('thead th')].map(th => th.textContent.trim());
            for (const row of table.querySelectorAll('tbody tr')) [...row.cells].forEach((cell, i) => { cell.dataset.label = columns[i] || ''; });
        }
    };
    const toPage = (type, id) => (type === 'ontology' ? KGComponents.inPlace(type, id) : `/tvbo/kg/${type}/${id}`);

    const usedBy = document.getElementById('kg-used-by');
    if (usedBy) {
        usedBy.innerHTML = Object.entries(item.used_by || {}).filter(([, summary]) => summary.names.length).map(([type, summary]) => {
            const more = summary.count > summary.names.length ? `<li>and ${summary.count - summary.names.length} more</li>` : '';
            const names = summary.names.map((name, i) => `<li><a href="${KGComponents.escapeHtml(toPage(summary.type, summary.ids[i]))}">${KGComponents.escapeHtml(name)}</a></li>`).join('');
            return `<h3>Used in ${KGComponents.escapeHtml(KGTypes.get(type).label.toLowerCase())} (${summary.count})</h3><ul class="tvbo-card-members">${names}${more}</ul>`;
        }).join('');
    }

    const metadata = document.getElementById('kg-metadata');
    if (!metadata) return;  // the full "Referenced by" list of a record shows no record section
    metadata.innerHTML = KGComponents.Metadata.render({ ...item, used_by: usedBy ? {} : item.used_by }, toPage);
    KGComponents.DetailPanel.typeset(metadata);

    const report = document.getElementById('kg-report');
    if (!item.report_url) return;
    fetch(item.report_url)
        .then(async resp => {
            if (!resp.ok) throw new Error((await resp.json()).errors);
            return resp.text();
        })
        .then(md => {
            report.innerHTML = `<div class="model-report">${renderMarkdownWithMath(md)}</div>`;
            asSections(report.firstElementChild);
            KGComponents.DetailPanel.typeset(report);
        })
        .catch(error => {
            const problem = document.createElement('p');
            problem.className = 'alert alert-warning';
            problem.textContent = `The report could not be written: ${error.message}`;
            report.replaceChildren(problem);
        });
})();
