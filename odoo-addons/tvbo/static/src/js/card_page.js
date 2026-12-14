/**
 * The behaviour of a term or record page (views/ontology_templates.xml): the identifier's Copy button, the tabs under the header, whose open tab is the address's #fragment so a link can open one or a section inside one, a graph wider than the screen opening on its centre, the filter box of a long list, and the List/Graph switch of the statements. Without it every tab panel and the statement list stay visible. It runs after term_graph.js, so a graph is centred once drawn.
 */
(() => {
    document.addEventListener('click', event => {
        const button = event.target.closest('.tvbo-copy');
        if (!button) return;
        (navigator.clipboard?.writeText(button.dataset.copy) ?? Promise.reject()).then(() => {  // no clipboard over plain HTTP
            button.nextElementSibling.textContent = 'Identifier copied';
            button.classList.add('is-done');
            setTimeout(() => { button.classList.remove('is-done'); button.nextElementSibling.textContent = ''; }, 2000);
        }).catch(() => { button.nextElementSibling.textContent = 'This browser did not allow copying; select the identifier and copy it by hand'; });
    });

    const tabs = [...document.querySelectorAll('.tvbo-tablist [role="tab"]')];
    const select = (tab, focus = false) => {
        for (const other of tabs) {
            const selected = other === tab;
            other.setAttribute('aria-selected', String(selected));
            other.tabIndex = selected ? 0 : -1;
            document.getElementById(other.getAttribute('aria-controls')).hidden = !selected;
        }
        if (focus) tab.focus();
    };
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    /** Open the tab the address's #fragment names, or the tab holding the element it names, and scroll to it; false when it names neither. */
    const follow = () => {
        const target = window.location.hash.length > 1 ? document.getElementById(decodeURIComponent(window.location.hash.slice(1))) : null;
        const panel = target?.closest('[role="tabpanel"]');
        const tab = panel && tabs.find(other => other.getAttribute('aria-controls') === panel.id);
        if (!tab) return false;
        select(tab);
        (target === panel ? tab.closest('.tvbo-card-tabs') : target).scrollIntoView({ behavior: still ? 'auto' : 'smooth', block: 'start' });
        return true;
    };
    if (tabs.length) {
        if (!follow()) select(tabs[0]);
        tabs.forEach((tab, index) => {
            tab.addEventListener('click', () => {
                select(tab);
                history.replaceState(null, '', `#${tab.getAttribute('aria-controls')}`);
            });
            tab.addEventListener('keydown', event => {
                const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
                if (step) select(tabs[(index + step + tabs.length) % tabs.length], true);
            });
        });
        window.addEventListener('hashchange', follow);
    }

    for (const filter of document.querySelectorAll('.tvbo-card-filter')) {
        const items = [...filter.nextElementSibling.children];
        filter.addEventListener('input', () => {
            const wanted = filter.value.trim().toLowerCase();
            for (const item of items) item.hidden = Boolean(wanted) && !item.textContent.toLowerCase().includes(wanted);
        });
    }

    const centre = frame => { frame.scrollLeft = (frame.scrollWidth - frame.clientWidth) / 2; frame.scrollTop = (frame.scrollHeight - frame.clientHeight) / 2; };  // a graph larger than its frame opens on its centre, the term
    document.querySelectorAll('.tvbo-graph-frame').forEach(centre);

    for (const group of document.querySelectorAll('.tvbo-view-switch')) {
        const buttons = [...group.querySelectorAll('button')];
        const panels = [...group.parentElement.querySelectorAll('[data-view-panel]')];
        for (const button of buttons) {
            button.addEventListener('click', () => {
                for (const other of buttons) other.setAttribute('aria-pressed', String(other === button));
                for (const panel of panels) panel.hidden = panel.dataset.viewPanel !== button.dataset.view;
                group.parentElement.querySelectorAll('.tvbo-graph-frame').forEach(centre);
            });
        }
    }
})();
