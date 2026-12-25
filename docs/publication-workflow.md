# Publication workflow — architecture note

How user-generated content (models, experiments, studies) goes from a private
draft to public community content, and how the two sharing mechanisms differ.
User-facing docs live in the platform docs site
(`odoo-addons/tvbo_platform_docs/docs/account/publishing.md` and
`…/account/reviewing.md`); this note is for maintainers.

## Two orthogonal mechanisms

| | Peer-to-peer **sharing** | **Publishing** |
|---|---|---|
| Field | `shared_user_ids` (M2M `res.users`) | `publication_state` state machine |
| Audience | named collaborators | everyone (once `published`) |
| Gate | none — instant, owner-driven | automated validation **+** peer review |
| Reversible | remove a collaborator | withdraw / unpublish → `draft` |

Effective read access to an element is the **union**:

```
owner  OR  user ∈ shared_user_ids  OR  publication_state == 'published'  OR  (reviewer AND publication_state == 'in_review')
```

This single rule lives in `tvbo.model_share.visibility_domain(model_name)`, which hides the saved elements the current user may not see together with the records made for them: the model and network inside a pushed experiment, the parameters and equations of a model saved from the builder. Those parts are recorded per element in `tvbo.share_part` when it is saved or pushed, and belong to that element alone (a name in another record links none of them). Every read path applies this rule: the Knowledge Graph (`controllers/kg_api.py`) uses the domain itself, and the REST API (`controllers/api.py`), the configurator endpoints (`controllers/model_configurator.py`) and the pages in `controllers/main.py` list and open records through `visible_records` and `visible_record` in `controllers/visibility.py`.

Outside the saved elements a record is curated, and public, only if the seed made it or a reviewer added it to the library through the builder's library route, which marks it (`curate`). Any other record that belongs to no element has lost its share row or never had one, whoever made it; nobody published it, so it is hidden from everyone (`_stray_ids`), and the seed's audit log counts such records per model. A model, experiment or study among them whose maker still has an account becomes that user's private draft at the next deploy (`repair`), and is published like any other draft, through the review. An administrator releases any other record that should be public with `env['tvbo.model_share'].curate(records)` in the Odoo shell. On top of that default:

- A visible record never shows a hidden record it links: the list, detail and YAML routes and the model page leave such a link out (`read_visible` and `visible` in `controllers/visibility.py`), and the Knowledge Graph names and expands only the linked records its reader may see and follows no path through a hidden record (`visible_along`).
- Deleting an element deletes the records made for it, all of it or nothing (`SavedElement.unlink`). Deleting a share row deletes its element unless that is published. Deleting a user deletes their elements that are not published; the published ones stay, without an owner.
- Outside the platform's own code only a reviewer's note is written on a share row (`ModelShare.write`): the row keeps its element, owner and collaborators, and its state changes through the workflow methods, which check who decides and log each decision.
- At every deploy the seed first drops every access right on a schema model that is not the administrators' (`_close_backend`, for a database whose upgrade failed or was skipped), then records the parts an element saved before parts were recorded still lacks and adopts the elements without a share row (`repair`). A step of the repair that fails changes nothing, is logged and tried again at the next deploy.

## Why it lives off the schema entities

Ownership/sharing/publication is a **platform** concern. Putting any of it on the
generated schema entities (`tvbo.dynamics`, `tvbo.simulation_experiment`,
`tvbo.study`) would leak non-schema fields into the strict YAML serialization the
ontology forbids. So it all lives in the platform-only `tvbo.model_share` model
(`models/model_sharing.py`); the schema entities stay field-free. One share row per
saved element, targeting exactly one of `dynamics_id` / `experiment_id` /
`study_id`.

## State machine

`publication_state` is the source of truth:

```
draft ──submit──▶ [run_technical_validation]
                      pass │            │ fail
                           ▼            ▼
                      in_review     stays draft (report saved)
                       │     │
                approve│     │reject (note required)
                       ▼     ▼
                  published   changes_requested ──resubmit──▶ …
                       │          ▲
                       └─send back┘ (reviewer, note required)
```

Transitions (all on `tvbo.model_share`):

- `submit_for_review()` — owner; validates, then `→ in_review` on pass. Schedules a to-do activity for each reviewer, which makes them followers of the row, and logs `submit`.
- `action_approve(note)` — reviewer; `→ published`, stamps `published_date` / `reviewer_id`, notifies owner with the note, releases the reviewers (deletes the row's to-dos and unsubscribes its followers), logs `approve` and empties the reviewer's note.
- `action_reject(note)` — reviewer; a submission or a published element `→ changes_requested`, note required, notifies owner, logs `reject` and keeps the note as the feedback the owner reads. On a published element this withdraws it from the public, also when its owner's account is gone.
- `withdraw()` — owner; any state `→ draft`.
- Backend button wrappers: `button_submit`, `button_approve`, `button_reject`, `button_revalidate` (raise `UserError` so the web client shows a dialog) and `button_open`, which opens the element's page on the website.

### The `visibility` compatibility mirror

`visibility` (`private` / `shared`) predates this workflow and is read in many
places. It is now a **stored computed** field: `shared` iff `published`. This keeps
every legacy read working unchanged while `publication_state` drives everything. Do
**not** write `visibility` directly — set `publication_state`.

Migration `migrations/19.0.1.0.2/pre-migrate.py` backfills `publication_state` from
the old `visibility` column *before* Odoo recomputes, so previously-shared elements
stay public across the upgrade.

## Automated technical validation

`run_technical_validation()` runs four checks and persists a JSON report
(`validation_report`, rendered to `validation_html`) plus `validation_state`:

1. **Metadata completeness** (`_vcheck_metadata`) — name/label, description ≥ 20
   chars, citation for studies, owner.
2. **Schema validity** (`_vcheck_schema`) — reuses
   `controllers/building_blocks_api.validate_instance` / `validate_experiment`
   (the same pydantic/LinkML validation as the YAML export).
3. **Reference integrity** (`_vcheck_references`) — no directly-referenced building
   block is another user's non-published content.
4. **Runnable smoke-test** (`_vcheck_runnable`, experiments only) — best-effort
   short run via the tvbo package. A missing runtime → **skipped** (not failed), so
   the web tier need not carry heavy backends.

`skipped` checks do not count against the pass/fail decision.

## Security

- New group **`group_tvbo_reviewer`** (implies `base.group_user`),
  category *TVBO Platform* — `security/platform_security.xml`.
- Owners read their own rows and collaborators the rows shared with them, and they write none: portal users and staff act through the controllers, which also decide who sees a published element.
- Reviewers read the rows of the elements they may see, those in review and the published ones, and write only their note on them; they decide through `action_approve` and `action_reject`, and see an element that awaits review with its parts on the website. A draft, and an element that was sent back, is read by its owner and the named collaborators alone; administrators read every row.
- The fields that name a row's element (`dynamics_id`, `experiment_id`, `study_id`) are read by the platform and by administrators only, and `display_name` gives the element's name only to a reader who may see the element, `(private)` to anyone else: Odoo reads both as superuser for chatter and for the form. For the same reason the owner is told of a decision by a notification of their own and not by a message in the row's chatter, a row's to-dos are deleted and its followers unsubscribed when it is decided or withdrawn, and the reference check names the slot that links another user's unpublished element, not the element.
- The generated schema models and the literature records are reached in the backend by administrators only (`scripts/generate_odoo_models.py`, `security/platform_security.xml`); staff and reviewers read and save through the platform's pages, so no draft is read through the backend. A reviewer changes no record of someone else: the library route creates new curated records and links only what the reviewer may see.
- `tvbo.publication_review` (append-only audit, written by the transitions) — owners read the rows of their own elements, reviewers those of the elements in review and of the published ones, administrators all.
- App flows still go through `sudo()` controllers; the record rules are
  defense-in-depth for any non-sudo/API path.

## UI

- **Portal** (`views/portal_templates.xml`, `static/src/js/portal_models.js`):
  My Models shows the state badge, collaborator chips and reviewer feedback, with
  actions Submit / Withdraw / Unpublish / Share / Unshare. New page `/my/shared`
  ("Shared with me"). Endpoints in `controllers/portal.py`.
- **Backend** (`views/publication_review_views.xml`): *Publications → Review Requests* queue (reviewer-only menu), form with the validation report, the buttons to approve, request changes, withdraw from publication, validate again and open the element on the website, audit history and chatter.

## Extension points

- **Enforce the runnable smoke-test**: in `_vcheck_runnable`, return a real
  `ok: False` instead of `skipped` when the runtime is absent, or gate on an
  `ir.config_parameter` flag.
- **Require N approvals**: `action_approve` currently publishes on the first
  approval. Add an approvals counter / M2M of approvers and only flip to
  `published` when the quorum is met.
- **Assign reviewers**: add a `reviewer_id` assignment step and scope the queue.
- **Async / heavy validation**: move `run_technical_validation` to a job queue and
  add a `validating` transient state if checks become expensive.
- **Publish studies**: `study_id` is already a supported target; wire a study
  submit entry point into the relevant UI when needed.
