/** The editor's page: gives the workspace its host, and the record the address names, as an experiment (`?experiment=12`) or as the part a new one starts from (`?dynamics=12`). */

const BLOCKS = { dynamics: 'Dynamics', network: 'Network', coupling: 'Coupling', observation: 'Observation', integration: 'Integrator' };
const API = '/tvbo/api/configurator';
/** Where a new experiment holds a part it keeps by name; every other part is a value of its own. */
const KEYED = { observation: (part) => ({ observations: part }), coupling: (part) => ({ network: { coupling: part } }) };

async function specAt(url) {
    const answer = await fetch(url).then((response) => response.json());
    if (!answer.success) throw new Error(typeof answer.errors === 'string' ? answer.errors : answer.error);
    return answer.data;
}

/** The experiment the address asks for, or undefined when it names none. */
async function requested() {
    const query = new URLSearchParams(location.search);
    if (query.get('experiment')) return specAt(`${API}/experiment/${encodeURIComponent(query.get('experiment'))}/spec`);
    const block = Object.keys(BLOCKS).find((name) => query.get(name));
    if (!block) return undefined;
    const record = await specAt(`${API}/instances/${BLOCKS[block]}/${encodeURIComponent(query.get(block))}/spec`);
    const name = record.name || block;
    return { id: 1, label: record.label || name, ...(KEYED[block] ? KEYED[block]({ [name]: record }) : { [block]: record }) };
}

const editor = document.getElementById('editor');
document.getElementById('wrap').style.setProperty('--editor-top', `${editor.parentElement.getBoundingClientRect().top + scrollY}px`);
const [{ httpHost }, spec] = await Promise.all([
    import(editor.dataset.bundle),
    requested().catch((error) => {
        const problem = document.getElementById('editor-problem');
        problem.textContent = `This record could not be opened: ${error.message}`;
        problem.hidden = false;
    }),
]);
if (spec) editor.spec = spec;
editor.host = httpHost('/tvbo');
