/** The Experiment Builder's page: gives the editor its host, and the record the address names, as an experiment (`?experiment=12`) or as the part a new one starts from (`?dynamics=12`). */

const query = new URLSearchParams(location.search);

/** Where a new experiment holds a record of each type the address can name. */
const PLACES = {
    dynamics: record => ({ dynamics: record }),
    network: record => ({ network: record }),
    integrator: record => ({ integration: record }),
    coupling: (record, name) => ({ network: { coupling: { [name]: record } } }),
    observation: (record, name) => ({ observations: { [name]: record } }),
};

async function recordOf(type, id) {
    const answer = await fetch(`/tvbo/kg/${type}/${encodeURIComponent(id)}/json`);
    if (answer.ok) return answer.json();
    const errors = answer.status === 422 ? (await answer.json()).errors : 'it does not exist, or you may not see it';
    throw new Error(typeof errors === 'string' ? errors : errors.map(error => `${error.loc.join('.')}: ${error.msg}`).join('; '));
}

/** The experiment the address asks for, or undefined when it names none. */
async function requested() {
    const type = ['experiment', ...Object.keys(PLACES)].find(name => query.get(name));
    if (!type) return undefined;
    const record = await recordOf(type, query.get(type));
    if (type === 'experiment') return record;
    const name = record.name || type;
    return { id: 1, label: record.label || name, ...PLACES[type](record, name) };
}

const editor = document.getElementById('editor');
document.getElementById('wrap').style.setProperty('--editor-top', `${editor.parentElement.getBoundingClientRect().top + scrollY}px`);
const [{ httpHost }, spec] = await Promise.all([
    import(editor.dataset.bundle),
    requested().catch(error => {
        const problem = document.getElementById('editor-problem');
        problem.textContent = `This record could not be opened: ${error.message}`;
        problem.hidden = false;
    }),
]);
if (spec) {
    editor.spec = spec;
    editor.known = Object.fromEntries(Object.entries({ experiment: 'SimulationExperiment', dynamics: 'Dynamics' }).filter(([type]) => query.has(type)).map(([type, cls]) => [cls, Number(query.get(type))]));
}
editor.host = httpHost('/tvbo');
