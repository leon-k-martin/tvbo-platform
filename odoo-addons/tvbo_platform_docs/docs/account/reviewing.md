---
title: Reviewing submissions (staff)
nav_label: Your Account
access_level: internal
sequence: 50
summary: How the review team approves or returns community publication requests.
---

# Reviewing publication requests

*This page is for internal staff in the **Publication Reviewer** group. Community
members submit content; reviewers decide whether it is published.*

## Who can review

Reviewers are internal Odoo users added to the **Publication Reviewer**
(`group_tvbo_reviewer`) group. Grant it in **Settings → Users → (user) → Other →
TVBO Platform → Publication Reviewer**, or by adding the user to the group record.
The approval of one reviewer is enough to publish, but nobody approves their own submission, administrators included. So the group needs at least two people if reviewers submit work of their own.

## The queue

![The Publications → Review Requests queue in the backend](img/publications-queue.webp)

Open **TVBO Database → Publications → Review Requests** in the backend. It lists the submissions that await review and the published elements, defaulting to **Awaiting review**. Rows are colour-coded: amber = awaiting review, green = published, red = validation failed. Filter by state, validation result, element kind or owner from the search bar, or “Decided by me” to find what you decided on. An element you sent back leaves the list until its owner submits it again: what they are working on is theirs alone.

Only submissions that already **passed automated validation** reach *In review* —
the platform blocks anything that fails the machine checks before it ever gets to
you, so you are reviewing scientific/editorial quality, not broken data.

## Reviewing one submission

Open a request. The form shows:

- **Automated validation** — the full report: metadata, schema, reference
  integrity and the runnable smoke-test. A *skipped* smoke-test (⚠) means no
  simulation runtime was available on the node; run it yourself if in doubt.
- **The element** — owner and kind. **Open on the website** shows the model, experiment or study itself, as its owner sees it.
- **History** — the append-only audit trail of every submit / validation /
  decision, with who and when.
- **Chatter** — messages to the reviewers the submission was assigned to. The owner is not mailed them but can read them, and is told of your decision, with your note, by a notification of their own.

### Approve

Click **Approve &amp; Publish**. The element becomes **Published** immediately: it appears in the Knowledge Graph, is loadable by id through the API, and the owner is notified. You are recorded as the deciding reviewer.

### Request changes

Put actionable feedback in **Reviewer note** (required), then click **Request changes**. The element returns to the owner as **Changes requested** with your note; they revise and resubmit, which re-runs validation and comes back to the queue. Be specific — the note is what the owner is sent.

### Withdraw a published element

A published element that should no longer be public (an error found later, a request by its author) is sent back the same way: open it from the queue (filter **Published**), put the reason in **Reviewer note** and click **Withdraw from publication**. It leaves the Knowledge Graph and the API at once (the drawing on the front page within five minutes) and returns to its owner as **Changes requested**. This also works for an element whose owner's account was deleted; nobody but an administrator sees it afterwards.

The note is asked for anew at every decision. After sending an element back you are returned to the queue.

### Re-run validation

**Re-run validation** runs the automated checks again on a submission that awaits review, which is useful if the underlying data or the building blocks it refers to changed since it was submitted.

## What to check as a reviewer

The machine already guaranteed the data is valid, complete and self-contained. Your
judgement covers what it can't:

- Is the science/method sound and correctly described?
- Is it a genuine, non-duplicate contribution to the community?
- Are attribution and citations appropriate?
- Does the (optional) runnable check actually produce sensible behaviour?

## How it works under the hood

- Ownership, sharing and publication state live in the platform-only
  `tvbo.model_share` model — never on the schema entities, so nothing leaks into
  the validated YAML.
- `publication_state` (`draft → in_review → changes_requested → published`) is the source of truth; the legacy `visibility` field is a computed mirror (`shared` iff `published`) that the API still reports.
- An element is visible to its owner, to the named collaborators (`shared_user_ids`), to the reviewers while it is in review and, once published, to everyone. A draft is never visible to reviewers or other staff, not even in the backend: only administrators reach the stored records there.
- Every transition is written to `tvbo.publication_review` for audit.

See the maintainer note in the repository (`docs/publication-workflow.md`) for the
full architecture and extension points (e.g. enforcing the runnable smoke-test or
requiring multiple approvals).
