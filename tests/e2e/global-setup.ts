import { execFileSync } from 'node:child_process';
import * as path from 'node:path';

/**
 * Seed the documentation fixture so the account-page captures (My Models, API Keys) run for real rather than skipping: a `docs-demo` portal user, the kind of account a sign-up creates, with a known password, one private saved model and one that a colleague shared with it. Idempotent. Runs the seed in the dev stack's odoo container via `docker compose exec`; if that is unavailable (e.g. CI against a remote instance), it logs and continues, and the account tests fall back to skipping.
 */
const DB = process.env.DOCS_DB || 'tvbo_dev';
const USER = process.env.DOCS_USER || 'docs-demo';
const PASS = process.env.DOCS_PASS || 'DocsDemo-2026';

const SEED = `
from odoo.addons.tvbo.models import pydantic_loader
Users, Shares = env['res.users'].sudo(), env['tvbo.model_share'].sudo()
def account(login, name):
    user = Users.search([('login', '=', login)], limit=1) or Users.create({'name': name, 'login': login, 'email': login + '@example.com'})
    user.write({'password': '${PASS}', 'group_ids': [(6, 0, [env.ref('base.group_portal').id])]})
    return user
def model(owner, label, description):
    spec = {'name': label.title().replace(' ', ''), 'label': label, 'description': description, 'parameters': {'a': {'value': 0.5, 'description': 'Decay rate'}}, 'state_variables': {'x': {'equation': {'rhs': '-a*x + y'}, 'initial_value': 0.1}, 'y': {'equation': {'rhs': '-x'}, 'initial_value': 0.0}}}
    return Shares.with_user(owner).sudo().save_element(pydantic_loader.validate(spec, 'Dynamics'))
demo = account('${USER}', 'Docs Demo')
model(demo, 'Damped oscillator', 'A linear oscillator with one decay rate, used to test coupling functions.')
model(account('docs-colleague', 'Alex Example'), 'Slow fast population', 'Two coupled variables with a slow recovery, shared for feedback.').write({'shared_user_ids': [(4, demo.id)]})
env.cr.commit()
print('FIXTURE_OK', demo.id)
`;

export default function globalSetup() {
  const repo = path.resolve(__dirname, '..', '..');
  try {
    const out = execFileSync(
      'docker',
      ['compose', 'exec', '-T', 'odoo', 'odoo', 'shell', '-d', DB,
       '--no-http', '--db_host=postgres', '--db_user=odoo', '--db_password=odoo'],
      { cwd: repo, input: `exec(${JSON.stringify(SEED)})`, encoding: 'utf8', timeout: 90_000, stdio: ['pipe', 'pipe', 'pipe'] },
    );
    console.log(out.includes('FIXTURE_OK')
      ? '[docs] fixture user seeded'
      : '[docs] fixture seed ran but no confirmation; account tests may skip');
  } catch (e) {
    console.warn('[docs] fixture seed skipped (docker stack not reachable):', (e as Error).message);
  }
}
