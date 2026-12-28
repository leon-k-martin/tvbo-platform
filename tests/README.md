# Tests

## Playwright e2e — `e2e/`

Drives a running platform (`http://localhost:8169` unless `TVBO_BASE_URL` names another).

```bash
make dev-up                     # start odoo + postgres
cd tests/e2e
npm install && npx playwright install chromium   # first time only
npx playwright test             # run the suite
```

The Experiment Builder's page, its calls and saving are covered by `odoo-addons/tvbo/tests/test_ui.py`, the editor itself by the tests of the package `tvbo-ui`.

### Portal: save & share models — `specs/portal.spec.ts`

Drives the ownership and visibility flow against the live stack: a model saved by a portal user is a private draft on `/my/models`, private drafts stay out of the Knowledge Graph and their pages are not found by others, sharing gives one colleague access, publishing needs a review, and only the owner can share, submit, withdraw or delete.

Extra env: `TVBO_DB` (default `tvbo_dev`), `TVBO_ADMIN_LOGIN` / `TVBO_ADMIN_PASSWORD`
(default `admin`/`admin`) — admin is used only to provision two throwaway portal
users; the records and users it creates are name-stamped per run.
