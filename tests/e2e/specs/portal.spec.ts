import { test, expect, APIRequestContext } from '@playwright/test';
import {
  newSession,
  login,
  jsonrpc,
  callKw,
  ensurePortalUser,
  ADMIN_LOGIN,
  ADMIN_PASSWORD,
} from '../helpers/auth';

/**
 * Sharing and publishing saved models, against a running platform:
 *   - a model saved from the Experiment Builder is a private draft on /my/models;
 *   - sharing it with a colleague (/share) shows it on their /my/shared and opens its page to them, and to nobody else;
 *   - /submit validates it and queues it for review, it never publishes by itself; once a reviewer approved it everyone finds it in the Knowledge Graph, and withdrawing it takes it out again;
 *   - only the owner can submit, withdraw, share or delete it.
 *
 * Requires the dev stack (`make dev-up`). Admin creds default to admin/admin —
 * override with TVBO_ADMIN_LOGIN / TVBO_ADMIN_PASSWORD / TVBO_DB.
 */

const stamp = Date.now();
const ALICE = { login: `e2e_alice_${stamp}`, password: 'alicepw123', name: `E2E Alice ${stamp}` };
const BOB = { login: `e2e_bob_${stamp}`, password: 'bobpw123', name: `E2E Bob ${stamp}` };
const P2P_NAME = `E2E-P2P-${stamp}`;
const PUB_NAME = `E2E-Publish-${stamp}`;
const PRIVATE_NAME = `E2E-Private-${stamp}`;

let admin: APIRequestContext;
let alice: APIRequestContext;
let bob: APIRequestContext;
let bobUid: number;
let p2p: Saved;
let pub: Saved;
let kept: Saved;

interface Saved { id: number; url: string; share: number }

const specOf = (name: string, description = `An end-to-end fixture model named ${name} with enough descriptive text.`) => ({
  name, label: name, description,
  state_variables: { x: { equation: { rhs: '-x' }, initial_value: 0.1 } },
});

/** Save a model as the Experiment Builder's Share column does; `known` is the saved model the editor has open, which it may replace. */
const push = (ctx: APIRequestContext, spec: object, known?: number) => ctx.post('/tvbo/ui/push', { data: { spec, visibility: 'private', cls: 'Dynamics', known } });

async function saveModel(ctx: APIRequestContext, name: string, description?: string, known?: number): Promise<Saved> {
  const res = await push(ctx, specOf(name, description), known);
  const { id, url, detail } = await res.json();
  expect(res.ok(), `save failed: ${detail}`).toBeTruthy();
  const [share] = await callKw(admin, 'tvbo.model_share', 'search', [[['dynamics_id', '=', id]]]);
  return { id, url, share };
}

async function stateOf(saved: Saved): Promise<string> {
  const [row] = await callKw(admin, 'tvbo.model_share', 'read', [[saved.share], ['publication_state']]);
  return row.publication_state;
}

/** Whether the Knowledge Graph lists a model of that name for the visitor `ctx`. */
async function listed(ctx: APIRequestContext, name: string): Promise<boolean> {
  return (await (await ctx.get('/tvbo/api/kg/data')).text()).includes(name);
}

test.describe.configure({ mode: 'serial' });

test.describe('TVBO portal: share & publish models', () => {
  test.beforeAll(async () => {
    admin = await newSession();
    await login(admin, ADMIN_LOGIN, ADMIN_PASSWORD);

    await ensurePortalUser(admin, ALICE.login, ALICE.password, ALICE.name);
    bobUid = await ensurePortalUser(admin, BOB.login, BOB.password, BOB.name);

    alice = await newSession();
    await login(alice, ALICE.login, ALICE.password);
    bob = await newSession();
    await login(bob, BOB.login, BOB.password);
  });

  test.afterAll(async () => {
    for (const saved of [p2p, pub, kept]) {
      if (saved) await jsonrpc(alice, `/my/models/${saved.share}/delete`, {}).catch(() => {});
    }
    await admin?.dispose();
    await alice?.dispose();
    await bob?.dispose();
  });

  test('saved models land in My Models as private drafts', async () => {
    p2p = await saveModel(alice, P2P_NAME);
    pub = await saveModel(alice, PUB_NAME);
    kept = await saveModel(alice, PRIVATE_NAME);

    const html = await (await alice.get('/my/models')).text();
    expect(html, 'saved model shown').toContain(P2P_NAME);
    expect(html).toContain(PRIVATE_NAME);
    // New workflow controls (not the old instant Share toggle).
    expect(html, 'offers Submit for review').toContain('Submit for review');
    expect(html, 'offers peer-to-peer Share').toContain('Share with');
    // Drafts start private.
    expect(await stateOf(kept)).toBe('draft');
  });

  test('a private draft is not exposed publicly', async () => {
    const anon = await newSession();
    expect(await listed(anon, PRIVATE_NAME), 'draft absent from the Knowledge Graph').toBeFalsy();
    expect((await anon.get(kept.url)).status(), 'the page of a draft is not found').toBe(404);
    await anon.dispose();
  });

  test('/my/models and /my/shared require login', async () => {
    const anon = await newSession();
    for (const path of ['/my/models', '/my/shared']) {
      const resp = await anon.get(path, { maxRedirects: 0 });
      expect([301, 302, 303], `${path} redirects anon`).toContain(resp.status());
      expect(resp.headers()['location'] || '').toContain('/web/login');
    }
    await anon.dispose();
  });

  // ---------------------------------------------------------------- p2p
  test('peer-to-peer share grants a colleague access without publishing', async () => {
    const res = await jsonrpc(alice, `/my/models/${p2p.share}/share`, { login: BOB.login });
    expect(res.success, `share failed: ${JSON.stringify(res)}`).toBeTruthy();

    // Bob sees it on his "Shared with me" page and can open its detail page.
    const shared = await (await bob.get('/my/shared')).text();
    expect(shared, 'shared model on Bob’s /my/shared').toContain(P2P_NAME);
    const detail = await bob.get(p2p.url);
    expect(detail.ok(), 'collaborator can view detail').toBeTruthy();
    expect(await detail.text()).toContain(P2P_NAME);

    // But it is not public.
    const anon = await newSession();
    expect(await listed(anon, P2P_NAME), 'a shared draft stays out of the public Knowledge Graph').toBeFalsy();
    await anon.dispose();
    expect(await (await bob.get('/my/models')).text(),
      'not on Bob’s own dashboard').not.toContain(P2P_NAME);

    // Owner can revoke it again.
    const un = await jsonrpc(alice, `/my/models/${p2p.share}/unshare`, { user_id: bobUid });
    expect(un.success).toBeTruthy();
    expect(await (await bob.get('/my/shared')).text(),
      'unshared model gone from Bob’s page').not.toContain(P2P_NAME);
  });

  // ------------------------------------------------------------ publish
  test('submitting runs validation and gates publication (never publishes directly)', async () => {
    const res = await jsonrpc(alice, `/my/models/${pub.share}/submit`, {});
    // Whatever the validation verdict, submitting alone must not publish.
    expect(await listed(bob, PUB_NAME), 'submit does not publish by itself').toBeFalsy();
    // The response always carries a structured validation report.
    expect(res.report, 'submit returns a validation report').toBeTruthy();
    expect(Array.isArray(res.report.checks)).toBeTruthy();
    if (res.success) {
      expect(res.state).toBe('in_review');
    } else {
      // A validation failure keeps it out of review with actionable issues.
      expect(res.report.checks.some((c: any) => !c.ok && !c.skipped)).toBeTruthy();
    }
  });

  test('a reviewer approval publishes it; withdraw unpublishes', async () => {
    test.skip((await stateOf(pub)) !== 'in_review', 'model did not pass automated validation in this environment');

    // Admin inherits Publication Reviewer via base.group_system.
    await callKw(admin, 'tvbo.model_share', 'action_approve', [[pub.share]]);
    expect(await stateOf(pub)).toBe('published');
    expect(await listed(bob, PUB_NAME), 'published model in the Knowledge Graph').toBeTruthy();
    expect(await (await bob.get(pub.url)).text(), 'attributed to its owner').toContain(ALICE.name);

    const wd = await jsonrpc(alice, `/my/models/${pub.share}/withdraw`, {});
    expect(wd.success).toBeTruthy();
    expect(await stateOf(pub)).toBe('draft');
    expect(await listed(bob, PUB_NAME)).toBeFalsy();
  });

  // --------------------------------------------------------- access control
  test('non-owners cannot submit, withdraw, share or delete', async () => {
    for (const [path, params] of [
      [`/my/models/${p2p.share}/submit`, {}],
      [`/my/models/${p2p.share}/withdraw`, {}],
      [`/my/models/${p2p.share}/share`, { login: BOB.login }],
      [`/my/models/${p2p.share}/delete`, {}],
    ] as [string, Record<string, unknown>][]) {
      const res = await jsonrpc(bob, path, params);
      expect(res.success, `bob must not succeed on ${path}`).toBeFalsy();
    }
    // And Bob's dashboard never lists models he does not own.
    expect(await (await bob.get('/my/models')).text()).not.toContain(P2P_NAME);
  });

  test('saving an opened model again updates it, and one of the same name that is not open is left alone', async () => {
    const name = `E2E-Update-${stamp}`;
    const first = await saveModel(alice, name, 'v1');
    const answer = await (await push(alice, specOf(name, 'v2 updated'))).json();
    expect(answer.taken).toMatchObject({ id: first.id, published: false });
    expect(await (await alice.get(first.url)).text()).not.toContain('v2 updated');
    const second = await saveModel(alice, name, 'v2 updated', first.id);
    expect(second).toEqual(first);
    expect(await (await alice.get(second.url)).text()).toContain('v2 updated');
    await jsonrpc(alice, `/my/models/${first.share}/delete`, {});
  });

  test('saving requires authentication', async () => {
    const anon = await newSession();
    expect((await push(anon, specOf(`E2E-Anon-${stamp}`))).status()).toBe(400);
    await anon.dispose();
  });
});
