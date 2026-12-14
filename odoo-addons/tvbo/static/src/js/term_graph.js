/**
 * The neighbourhood graphs of a term page (views/ontology_templates.xml), as graphs a reader can grow. Each `.tvbo-graph-frame` carries the drawing term_resolver.neighbourhood laid out in `data-graph`. A term's box is a link to its page; the round badge on its right edge expands it, and so does the whole of a count box, which has no page of its own; a count box into its members and a TVB-O term into the terms around it (fetched from its page with `?graph=json`), and folds away again what it added. New boxes form one column on the outer side of the box that added them (beside it for a box left or right of the term, as an indented list under or over it otherwise), joined to it by right-angled lines that cross no box, and move outwards until they cover nothing already drawn; the drawing stays at its own size and scrolls in its frame. The `.tvbo-graph-selection` line after the frame names the box under the pointer or the keyboard.
 */
(() => {
    const SVG = 'http://www.w3.org/2000/svg';
    const GAP = 14;
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

    const element = (name, attributes = {}, parent = null) => {
        const node = document.createElementNS(SVG, name);
        for (const [key, value] of Object.entries(attributes)) if (value !== null && value !== undefined) node.setAttribute(key, value);
        if (parent) parent.appendChild(node);
        return node;
    };
    const cut = (text, chars) => (text.length <= chars ? text : `${text.slice(0, chars - 1)}…`);
    const sized = (item, member, named = !member) => {
        const text = cut(member ? item.text.replace(/ \([^)]*\)$/, '') : item.text, 24);
        const relation = named ? cut(item.relation || '', 28) : '';
        return { ...item, text, relation, w: Math.max(7.6 * text.length, 6.6 * relation.length) + 22, h: relation ? 38 : 26 };
    };
    const expandable = node => node.kind !== 'centre' && Boolean(node.members?.length || node.expand);
    const overlaps = (a, b) => Math.abs(a.x - b.x) * 2 < a.w + b.w + GAP && Math.abs(a.y - b.y) * 2 < a.h + b.h + GAP;

    function grow(frame) {
        const drawing = JSON.parse(frame.dataset.graph);
        const svg = frame.querySelector('svg.tvbo-graph');
        const selection = frame.parentElement.querySelector('.tvbo-graph-selection');
        const hint = selection?.textContent;
        const nodes = new Map(drawing.nodes.map(node => [node.id, { ...node, owners: new Set(['page']), added: [] }]));
        const links = drawing.edges.map(edge => ({ source: edge.source, target: edge.target, dashed: edge.dashed, owner: 'page' }));
        const centre = nodes.get(drawing.nodes[0].id);

        const exitPoint = (from, to) => {
            const dx = to.x - from.x;
            const dy = to.y - from.y;
            const scale = Math.min(dx ? from.w / 2 / Math.abs(dx) : Infinity, dy ? from.h / 2 / Math.abs(dy) : Infinity);
            return [from.x + dx * scale, from.y + dy * scale];
        };
        const path = link => {
            const source = nodes.get(link.source);
            const target = nodes.get(link.target);
            if (!link.tree) {
                const [x1, y1] = exitPoint(source, target);
                const [x2, y2] = exitPoint(target, source);
                return `M${x1},${y1} L${x2},${y2}`;
            }
            const [parent, child] = link.inward ? [target, source] : [source, target];
            const points = link.tree === 'x'
                ? [[parent.x + Math.sign(child.x - parent.x) * parent.w / 2, parent.y], [link.spine, parent.y], [link.spine, child.y], [child.x - Math.sign(child.x - parent.x) * child.w / 2, child.y]]
                : [[link.spine, parent.y + Math.sign(child.y - parent.y) * parent.h / 2], [link.spine, child.y], [child.x - child.w / 2, child.y]];
            if (link.inward) points.reverse();
            return `M${points.map(point => point.join(',')).join(' L')}`;
        };

        function show(node) {
            if (!selection) return;
            if (!node) { selection.textContent = hint; return; }
            selection.replaceChildren();
            const name = document.createElement('strong');
            name.textContent = node.title.replace(/ \(https?:\/\/.*\)$/, '');
            selection.append(name, node.relation ? ` (${node.relation})` : '');
        }

        function draw() {
            const all = [...nodes.values()];
            const left = Math.min(...all.map(n => n.x - n.w / 2)) - 18;
            const top = Math.min(...all.map(n => n.y - n.h / 2)) - 18;
            const width = Math.max(...all.map(n => n.x + n.w / 2)) + 18 - left;
            const height = Math.max(...all.map(n => n.y + n.h / 2)) + 18 - top;
            svg.setAttribute('viewBox', `${left} ${top} ${width} ${height}`);
            svg.style.width = `${Math.max(width, Math.min(frame.clientWidth, 760))}px`;
            svg.replaceChildren();
            element('path', { d: 'M0,0 L10,5 L0,10 z' }, element('marker', { id: `${frame.id}-arrow`, viewBox: '0 0 10 10', refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: 'auto-start-reverse' }, element('defs', {}, svg)));
            for (const link of links) element('path', { class: 'tvbo-graph-edge', d: path(link), fill: 'none', 'stroke-dasharray': link.dashed ? '5 4' : null, 'marker-end': `url(#${frame.id}-arrow)` }, svg);
            for (const node of all) {
                const counts = node.kind === 'count' && expandable(node);
                const body = node.href && node.kind !== 'centre' && !counts ? element('a', { href: node.href, class: `tvbo-graph-node tvbo-graph-node--${node.kind}` }, svg) : element('g', { class: `tvbo-graph-node tvbo-graph-node--${node.kind}${counts ? ' is-toggle' : ''}` }, svg);
                if (counts) body.addEventListener('click', () => toggle(node));
                element('title', {}, body).textContent = node.title;
                element('rect', { x: node.x - node.w / 2, y: node.y - node.h / 2, width: node.w, height: node.h, rx: 6 }, body);
                const lines = node.relation ? (node.inward ? [[node.text, -2, ''], [node.relation, 13, 'tvbo-graph-relation']] : [[node.relation, -4, 'tvbo-graph-relation'], [node.text, 12, '']]) : [[node.text, 4, '']];
                for (const [text, dy, cls] of lines) element('text', { x: node.x, y: node.y + dy, 'text-anchor': 'middle', class: cls || null }, body).textContent = text;
                for (const [type, handler] of [['mouseenter', () => show(node)], ['focus', () => show(node)], ['mouseleave', () => show(null)], ['blur', () => show(null)]]) body.addEventListener(type, handler);
                if (!expandable(node)) continue;
                const cx = node.x + node.w / 2;
                const cy = node.y;
                const badge = element('g', { class: `tvbo-graph-badge${node.expanded ? ' is-open' : ''}`, tabindex: 0, role: 'button', 'aria-expanded': String(Boolean(node.expanded)), 'aria-label': `${node.expanded ? 'Fold' : 'Expand'} ${node.title.replace(/ \(https?:\/\/.*\)$/, '')}` }, svg);
                element('title', {}, badge).textContent = node.expanded ? 'Fold' : 'Expand';
                element('circle', { cx, cy, r: 9 }, badge);
                element('path', { d: `M${cx - 4},${cy} h8${node.expanded ? '' : ` M${cx},${cy - 4} v8`}` }, badge);
                badge.addEventListener('click', () => toggle(node));
                badge.addEventListener('keydown', event => {
                    if (event.key === 'Enter' || event.key === ' ') {
                        event.preventDefault();
                        toggle(node, true);
                    }
                });
            }
        }

        function reveal(ids) {
            const shown = ids.map(id => nodes.get(id)).filter(Boolean);
            if (!shown.length) return;
            const [left, top, width] = svg.getAttribute('viewBox').split(' ').map(Number);
            const scale = svg.clientWidth / width;
            const x = (Math.min(...shown.map(n => n.x - n.w / 2)) + Math.max(...shown.map(n => n.x + n.w / 2))) / 2;
            const y = (Math.min(...shown.map(n => n.y - n.h / 2)) + Math.max(...shown.map(n => n.y + n.h / 2))) / 2;
            frame.scrollTo({ left: (x - left) * scale - frame.clientWidth / 2, top: (y - top) * scale - frame.clientHeight / 2, behavior: still ? 'auto' : 'smooth' });
        }

        async function toggle(node, focus = false) {
            if (node.busy) return;  // a second click while its terms are fetched would add them twice
            node.busy = true;
            try {
                if (node.expanded) fold(node);
                else await unfold(node);
            } finally {
                node.busy = false;
            }
            draw();
            if (node.expanded) reveal([node.id, ...node.added]);
            if (focus) [...svg.querySelectorAll('.tvbo-graph-badge')].find(badge => badge.getAttribute('aria-label').endsWith(node.title.replace(/ \(https?:\/\/.*\)$/, '')))?.focus();
        }

        async function unfold(node) {
            let items = node.members || [];
            const member = items.length > 0;
            if (!member && node.expand) {
                const response = await fetch(node.expand, { headers: { Accept: 'text/html' } });
                items = response.ok ? await response.json() : [];
            }
            node.expanded = true;
            const fresh = [];
            const shared = new Set(items.map(item => item.relation).filter(Boolean)).size <= 1;  // the count box already names the one relation its members share
            for (const item of items) {
                const known = nodes.get(item.id);
                const child = known || { ...sized(item, member, !member || !shared), owners: new Set(), added: [] };
                if (!known) fresh.push(child);
                child.owners.add(node.id);
                const linked = links.some(link => (link.source === node.id && link.target === child.id) || (link.source === child.id && link.target === node.id));
                if (!linked && child !== node) links.push({ source: item.inward ? child.id : node.id, target: item.inward ? node.id : child.id, dashed: item.dashed, inward: item.inward, owner: node.id, fresh: !known });
            }
            place(node, fresh);
            node.added = fresh.map(child => child.id);
            const start = new Map(fresh.map(child => [child.id, [child.x, child.y]]));
            for (const child of fresh) nodes.set(child.id, child);
            if (still || !fresh.length) return;
            await new Promise(resolve => {
                const began = performance.now();
                const step = now => {
                    const t = Math.min(1, (now - began) / 260);
                    const eased = 1 - (1 - t) ** 3;
                    for (const child of fresh) {
                        const [x1, y1] = start.get(child.id);
                        child.x = node.x + (x1 - node.x) * eased;
                        child.y = node.y + (y1 - node.y) * eased;
                    }
                    draw();
                    if (t < 1) requestAnimationFrame(step);
                    else resolve();
                };
                requestAnimationFrame(step);
            });
        }

        function place(node, fresh) {
            if (!fresh.length) return;
            const dx = node.x - centre.x;
            const dy = node.y - centre.y;
            const across = Math.abs(dx) >= Math.abs(dy) * 1.2 ? 'x' : 'y';
            const sign = (across === 'x' ? dx : dy) >= 0 ? 1 : -1;
            const wide = Math.max(...fresh.map(child => child.w));
            const spine = across === 'x' ? node.x + sign * (node.w / 2 + 22) : node.x - node.w / 2 + 16;
            const others = [...nodes.values()];
            const tall = fresh.reduce((sum, child) => sum + child.h, 0) + 6 * (fresh.length - 1);
            for (let push = 0; push < 80; push++) {
                let y = across === 'x' ? node.y - tall / 2 : node.y + sign * (node.h / 2 + 14 + push * 24);
                for (const child of sign > 0 || across === 'x' ? fresh : [...fresh].reverse()) {
                    if (across === 'x') {
                        child.x = node.x + sign * (node.w / 2 + 44 + push * 24 + wide / 2);
                        child.y = y + child.h / 2;
                        y += child.h + 6;
                    } else {
                        child.x = spine + 16 + child.w / 2;
                        child.y = y + sign * child.h / 2;
                        y += sign * (child.h + 6);
                    }
                }
                if (!fresh.some(child => others.some(other => overlaps(child, other)))) break;
            }
            for (const link of links) if (link.owner === node.id && link.fresh) Object.assign(link, { tree: across, spine });
        }

        function fold(node) {
            node.expanded = false;
            for (let i = links.length - 1; i >= 0; i--) if (links[i].owner === node.id) links.splice(i, 1);
            for (const id of node.added) {
                const child = nodes.get(id);
                if (!child) continue;
                child.owners.delete(node.id);
                if (child.owners.size) continue;
                if (child.expanded) fold(child);
                nodes.delete(id);
            }
            for (let i = links.length - 1; i >= 0; i--) if (!nodes.has(links[i].source) || !nodes.has(links[i].target)) links.splice(i, 1);
            node.added = [];
        }

        draw();
    }

    document.querySelectorAll('.tvbo-graph-frame[data-graph]').forEach((frame, index) => {
        frame.id = frame.id || `tvbo-graph-${index}`;
        grow(frame);
    });
})();
