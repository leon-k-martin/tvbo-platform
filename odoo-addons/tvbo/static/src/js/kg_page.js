/**
 * The record section of a card page (``/ontology/<path>`` or ``/tvbo/kg/<type>/<id>``): draws the knowledge-graph item the server embeds as JSON in ``#kg-item``'s ``data-item`` as the browser's modal draws it (its type, the Experiment Builder link, its report and its metadata), with each linked record opening its own page. Needs kg_types.js and kg_components.js, and marked and MathJax for the report.
 */
(() => {
    const embedded = document.getElementById('kg-item');
    if (!embedded) return;
    const item = JSON.parse(embedded.dataset.item);
    const entry = KGTypes.get(item.type);
    document.getElementById('kg-type').textContent = entry.label;
    const builder = document.getElementById('kg-builder');
    if (entry.builder) {
        builder.href = `/tvbo/configurator?${entry.builder}=${encodeURIComponent(item.id)}`;
        builder.hidden = false;
    }
    const toPage = (type, id) => (type === 'ontology' ? KGComponents.inPlace(type, id) : `/tvbo/kg/${type}/${id}`);

    const metadata = document.getElementById('kg-metadata');
    if (!metadata) return;  // the full "Referenced by" list of a record shows no record section
    metadata.innerHTML = KGComponents.Metadata.render(item, toPage);
    KGComponents.DetailPanel.typeset(metadata);

    const report = document.getElementById('kg-report');
    if (!item.report_url) return;
    fetch(item.report_url)
        .then(resp => (resp.ok ? resp.text() : ''))
        .then(md => {
            if (!md) return;
            report.innerHTML = `<div class="model-report">${renderMarkdownWithMath(md)}</div>`;
            KGComponents.DetailPanel.typeset(report);
        })
        .catch(() => {});
})();
