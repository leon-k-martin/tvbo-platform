# -*- coding: utf-8 -*-
"""Platform-only ownership, sharing & **publication workflow** for user content.

Sharing/publication is a *platform* concern, not part of the TVBO data schema: a
model's owner and publication state must never end up in the schema-validated
YAML (the ontology forbids extra fields). So this metadata lives in its own
table, ``tvbo.model_share``, and the schema-generated entities
(``tvbo.dynamics`` / ``tvbo.simulation_experiment`` / ``tvbo.study``) are left
completely untouched — no fields added, nothing to leak into serialization.

Publication is **gated**, not a one-click toggle. A saved element travels a
small state machine before it becomes visible to the community:

    draft ──submit──▶ [automated technical validation]
                          │ pass                 │ fail
                          ▼                       ▼
                      in_review  ◀── resubmit ── (stays draft, issues shown)
                       │      │
                 approve│      │reject
                        ▼      ▼
                   published   changes_requested ──revise & resubmit──▶ …
                        │          ▲
                        └─send back┘

- **Technical validation** (``run_technical_validation``) runs automatically on
  submit — schema validity, metadata completeness, reference integrity and a
  best-effort runnable smoke-test. It must pass before a human ever sees it.
- **Peer review** is done by internal staff in ``group_tvbo_reviewer``. The approval of a single reviewer, who is not its owner, publishes the element; a rejection returns it to the owner with a note, and so does sending back an element that is published, which takes it off the public site. Every transition is written to ``tvbo.publication_review`` for an auditable trail.

The state machine is the single source of truth: what a user may see follows from ``publication_state``, the owner and the collaborators (``hidden_ids``). The legacy ``visibility`` field (``shared`` iff ``published``) is computed from the state and only reported by the REST API.
"""
import functools
import json
import logging

from markupsafe import Markup
from odoo import SUPERUSER_ID, _, api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError

from tvbo.utils import to_dict
from tvbo_ui import apart

from .ingest import MADE, SCHEMA_MODELS, _camel_to_snake, _create_record, markers, store_as_given, unset_fields

_logger = logging.getLogger(__name__)

# Publication lifecycle. ``published`` is the only public state.
PUBLICATION_STATES = [
    ('draft', 'Draft'),
    ('in_review', 'In review'),
    ('changes_requested', 'Changes requested'),
    ('published', 'Published'),
]

REVIEWER_GROUP = 'tvbo.group_tvbo_reviewer'

# A share targets exactly one saved element; these are the supported kinds, a kind that may contain another after it.
_TARGET_FIELDS = {
    'dynamics_id': ('tvbo.dynamics', 'model'),
    'experiment_id': ('tvbo.simulation_experiment', 'experiment'),
    'study_id': ('tvbo.study', 'study'),
}
_LIBRARY = '__tvbo_library__'
"""Namespace of the external IDs that mark a record an administrator added to the library (:meth:`ModelShare.curate`). It is no addon, so an upgrade never prunes these rows, and Odoo drops each with its record."""


class NameTaken(ValueError):
    """A save under a name that *share*, another element of the user, already has."""

    def __init__(self, share):
        super().__init__(_('You already have another one with this name.'))
        self.share = share


def _share_field(model_name):
    """The share field that targets ``model_name``, or ``None`` for models that are never shared."""
    return next((fname for fname, (model, _kind) in _TARGET_FIELDS.items() if model == model_name), None)


BUILDER_TYPES = ('experiment', 'dynamics', 'network', 'integrator', 'coupling', 'observation')
"""The Knowledge Graph's types of record the Experiment Builder opens: an experiment as it is, any other as a part of a new one (``static/src/js/editor.js``)."""


def builder_url(entity_type, record_id):
    """The address that opens a record in the Experiment Builder; None for a type it does not open."""
    return f'/tvbo/configurator?{entity_type}={record_id}' if entity_type in BUILDER_TYPES else None


class ModelShare(models.Model):
    _name = 'tvbo.model_share'
    _description = 'Ownership, sharing & publication metadata for a user-saved element (platform-only)'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'write_date desc'

    # ------------------------------------------------------------------ #
    # Target: exactly one saved element (model, experiment or study).
    # Both/all FKs are optional; the constraint below enforces exactly-one.
    # NULLs are distinct in Postgres, so unique(<fk>) acts as one-share-per-
    # target without clashing across the three columns.
    # ------------------------------------------------------------------ #
    dynamics_id = fields.Many2one(
        'tvbo.dynamics', string='Model', ondelete='cascade', index=True, groups='base.group_system',
        help='The saved model this record describes. Read by the platform and by administrators: the field would give its reader the name of the element.')
    experiment_id = fields.Many2one(
        'tvbo.simulation_experiment', string='Experiment', ondelete='cascade', index=True, groups='base.group_system',
        help='The saved experiment this record describes.')
    study_id = fields.Many2one(
        'tvbo.study', string='Study', ondelete='cascade', index=True, groups='base.group_system',
        help='The saved study this record describes.')

    part_ids = fields.One2many('tvbo.share_part', 'share_id', groups='base.group_system')
    owner_user_id = fields.Many2one(
        'res.users', string='Owner', ondelete='set null', index=True,
        default=lambda self: self.env.user.id,
        help='User who saved the element; empty once that user was deleted. Only a published element outlives its owner.')

    shared_user_ids = fields.Many2many(
        'res.users', 'tvbo_model_share_user_rel', 'share_id', 'user_id',
        string='Shared with', copy=False,
        help='Specific people you have granted access to this element. They can '
             'view and load it even while it is private/draft. This is direct '
             'peer-to-peer sharing — it does NOT publish to the community.')
    shared_user_count = fields.Integer(
        string='# collaborators', compute='_compute_shared_user_count')
    access_scope = fields.Selection(
        selection=[('private', 'Private'), ('collaborators', 'Shared with people'),
                   ('public', 'Public')],
        string='Who can access', compute='_compute_access_scope', store=True,
        help='Private: only you. Shared with people: you and named collaborators. '
             'Public: everyone (published).')

    # display_name is provided by base; we only override _compute_display_name below.
    element_kind = fields.Char(compute='_compute_element_kind', store=True,
                               help='model / experiment / study.')

    # ------------------------------------------------------------------ #
    # Publication state machine (the source of truth).
    # ------------------------------------------------------------------ #
    publication_state = fields.Selection(
        selection=PUBLICATION_STATES, string='Publication', default='draft',
        required=True, index=True, tracking=True, copy=False,
        help='Draft: private to the owner. In review: passed automated '
             'validation, awaiting a reviewer. Changes requested: a reviewer '
             'sent it back. Published: approved and visible to everyone.')

    visibility = fields.Selection(
        selection=[('private', 'Private'), ('shared', 'Shared')],
        string='Visibility', compute='_compute_visibility', store=True, index=True,
        help='Derived from the publication state: an element is Shared (public) '
             'only once it has been published. Do not write this directly — drive '
             'the publication_state instead.')

    submitted_date = fields.Datetime(string='Submitted', readonly=True, copy=False)
    published_date = fields.Datetime(string='Published', readonly=True, copy=False)
    reviewer_id = fields.Many2one(
        'res.users', string='Decided by', readonly=True, copy=False,
        help='Reviewer who approved or last decided on this submission.')

    # ------------------------------------------------------------------ #
    # Automated technical validation.
    # ------------------------------------------------------------------ #
    validation_state = fields.Selection(
        selection=[('not_run', 'Not run'), ('passed', 'Passed'), ('failed', 'Failed')],
        string='Validation', default='not_run', required=True, copy=False, tracking=True)
    validation_report = fields.Text(
        string='Validation report (JSON)', readonly=True, copy=False,
        help='Structured result of the last automated technical validation.')
    validation_html = fields.Html(
        string='Validation result', compute='_compute_validation_html', sanitize=False)
    validation_date = fields.Datetime(string='Last validated', readonly=True, copy=False)

    # Reviewer's working note (used by the backend approve/reject buttons).
    review_decision_note = fields.Text(
        string='Reviewer note', copy=False,
        help='Feedback sent to the owner with the review decision. Required when '
             'requesting changes.')

    review_log_ids = fields.One2many(
        'tvbo.publication_review', 'share_id', string='Review history', readonly=True)

    # Odoo 19: SQL constraints are declared as models.Constraint attributes.
    _dynamics_uniq = models.Constraint(
        'unique(dynamics_id)', 'Each model can have only one sharing record.')
    _experiment_uniq = models.Constraint(
        'unique(experiment_id)', 'Each experiment can have only one sharing record.')
    _study_uniq = models.Constraint(
        'unique(study_id)', 'Each study can have only one sharing record.')

    # ------------------------------------------------------------------ #
    # Computes & constraints
    # ------------------------------------------------------------------ #
    @api.depends('publication_state')
    def _compute_visibility(self):
        for share in self:
            share.visibility = 'shared' if share.publication_state == 'published' else 'private'

    @api.depends('shared_user_ids')
    def _compute_shared_user_count(self):
        for share in self:
            share.shared_user_count = len(share.shared_user_ids)

    @api.depends('publication_state', 'shared_user_ids')
    def _compute_access_scope(self):
        for share in self:
            if share.publication_state == 'published':
                share.access_scope = 'public'
            elif share.shared_user_ids:
                share.access_scope = 'collaborators'
            else:
                share.access_scope = 'private'

    @api.depends('dynamics_id', 'experiment_id', 'study_id')
    def _compute_element_kind(self):
        for share in self:
            share.element_kind = _TARGET_FIELDS.get(share._target_field(), (False, False))[1]

    @api.depends('dynamics_id', 'experiment_id', 'study_id', 'publication_state')
    @api.depends_context('uid')
    def _compute_display_name(self):
        """The element's name and state. The name is given to a reader who may see the element and to administrators: chatter and the form read this field as the platform, also for a reader who may not read the row."""
        hidden_ids, administrator = self.hidden_ids(), self.env.user._is_system()
        for share in self:
            target = share.target
            if not target:
                label = _('(empty)')
            elif administrator or target.id not in hidden_ids(target._name):
                label = target.display_name or _('(unnamed)')
            else:
                label = _('(private)')
            state = dict(PUBLICATION_STATES).get(share.publication_state, '')
            share.display_name = '%s — %s' % (label, state)

    @api.depends('validation_report')
    def _compute_validation_html(self):
        for share in self:
            share.validation_html = share._render_validation_html()

    @api.constrains('dynamics_id', 'experiment_id', 'study_id')
    def _check_target(self):
        """A share describes exactly one element, and never one of the curated ground truth, which nobody owns."""
        for share in self:
            filled = sum(1 for fname in _TARGET_FIELDS if share[fname])
            if filled != 1:
                raise ValidationError(_('A share must reference exactly one of a model, an experiment or a study.'))
            if markers(self.env, share.target._name, share.target.ids):
                raise ValidationError(_('“%s” belongs to the curated ground truth and cannot be saved as someone\'s own.') % share.target.display_name)

    # ------------------------------------------------------------------ #
    # Target helpers
    # ------------------------------------------------------------------ #
    def _target_field(self):
        """The name of the field that holds this share's element, None without one. It is read as the platform, as the element is: only administrators reach either in the backend, and who may see an element is settled before its sharing entry is used."""
        self.ensure_one()
        share = self.sudo()
        return next((fname for fname in _TARGET_FIELDS if share[fname]), None)

    @property
    def target(self):
        """The shared record itself (a dynamics, experiment or study)."""
        fname = self._target_field()
        return self.sudo()[fname] if fname else self.env['tvbo.dynamics']

    # ------------------------------------------------------------------ #
    # Access resolution — the single rule every read path should use.
    # ------------------------------------------------------------------ #
    @api.private
    def hold(self, made):
        """Record *made*, recordsets, as the parts of this element: the records a save or a push made for it, which are listed and opened where the element is and deleted with it."""
        self.ensure_one()
        self.env['tvbo.share_part'].sudo().create([{'share_id': self.id, 'res_model': record._name, 'res_id': record.id} for records in made for record in records if record != self.target])

    @api.model
    @api.private
    def of(self, model_name, rec_id):
        """The sharing entry of the element *rec_id* of *model_name*; empty for a record nobody saved."""
        share_field = _share_field(model_name)
        return self.search([(share_field, '=', rec_id)]) if share_field else self.browse()

    @api.private
    def page_url(self):
        """The address of this element's page in the Knowledge Graph."""
        return f'/tvbo/kg/{self._target_field().removesuffix("_id")}/{self.target.id}'

    @api.private
    def editor_url(self):
        """The address that opens this element in the Experiment Builder (:func:`builder_url`)."""
        return builder_url(self._target_field().removesuffix('_id'), self.target.id)

    @api.model
    @api.private
    def saved_model(self, spec):
        """The model that *spec*, a validated tvbo object, is saved in."""
        model_name = 'tvbo.' + _camel_to_snake(type(spec).__name__)
        if not _share_field(model_name):
            raise ValueError(_('Only models, experiments and studies are saved to an account.'))
        return model_name

    @api.model
    @api.private
    def owned(self, model_name):
        """The sharing entries of the current user's saved elements of the model *model_name*."""
        return self.sudo().search([(_share_field(model_name), '!=', False), ('owner_user_id', '=', self.env.uid)])

    @api.model
    @api.private
    def save_element(self, spec, known=None):
        """Save *spec*, a model, an experiment or a study as a validated tvbo object, as the current user's, and return its sharing entry: a new private draft, or in place of their element whose id is *known*, under a new name if *spec* has one. That element keeps its id, its collaborators and its history, and goes back to draft if it was reviewed. A name that another element of theirs has is refused (:class:`NameTaken`), and a save that fails changes nothing."""
        model_name = self.saved_model(spec)
        share_field = _share_field(model_name)
        owned, rec_name = self.owned(model_name), self.env[model_name]._rec_name
        share, name = owned.filtered(lambda share: share.target.id == known), getattr(spec, rec_name)
        namesakes = owned.filtered(lambda share: name and share.target[rec_name] == name)
        if namesakes and share not in namesakes:
            raise NameTaken(namesakes[0])
        with self.env.cr.savepoint():
            made = {MADE: []}
            record = self.env[model_name].sudo().browse(_create_record(self.env, model_name, spec.model_dump(mode='python', by_alias=True, exclude_none=True), made))
            if share:
                parts = share.part_ids.records()
                share.target._take_over(record)
                made[MADE].remove(record)
                for records in [*parts, record]:
                    records.exists().unlink()
                share.part_ids.gone().unlink()
                if share.publication_state in ('in_review', 'published'):  # what is stored is no longer what was reviewed
                    share.withdraw()
            else:
                share = self.sudo().create({share_field: record.id, 'owner_user_id': self.env.uid})
            share.hold(made[MADE])
        return share

    def _made_with(self):
        """What was made for this element: the records reached from it through records its maker created in the same transaction, and for a model the children its owner made (:meth:`Dynamics._saved_model_children`). What the seed made, a record whose maker was deleted and a record an administrator added to the library are none of them."""
        target = self.target
        maker = target.create_uid
        made, reached = [target], {target}
        if maker and maker.id != SUPERUSER_ID:
            for record in made:
                for name, field in record._fields.items():
                    if field.relational and field.comodel_name in SCHEMA_MODELS:
                        new = [linked for linked in record[name] if linked not in reached and linked.create_uid == maker and linked.create_date == target.create_date]
                        made += new
                        reached.update(new)
        if self.dynamics_id and self.owner_user_id:
            made += [child for children in target._saved_model_children() for child in children if child not in reached and child.create_uid == self.owner_user_id]
        library_ids = functools.cache(self._library_ids)
        return [record for record in made if record.id not in library_ids(record._name)]

    @api.private
    def held(self):
        """The records recorded as parts of these elements (:meth:`hold`)."""
        return {record for records in self.part_ids.records() for record in records}

    def _hold_made(self):
        """Record the parts (:meth:`_made_with`) this element still lacks."""
        held = self.held()
        self.hold([record for record in self._made_with() if record not in held])

    def _adopt_strays(self, share_field):
        """Give each record of the element type under *share_field* that has no sharing entry to the user who made it, as a draft with its parts. A record that the public user made, that the seed keeps or whose maker was deleted belongs to nobody and stays hidden."""
        model_name = _TARGET_FIELDS[share_field][0]
        stray_ids = self.search([])._stray_ids(model_name)
        kept_by_seed, held = markers(self.env, model_name, stray_ids).mapped('res_id'), set()
        # Highest id first: a record is made after the records it contains, which then come back as its parts.
        for stray in self.env[model_name].browse(sorted(stray_ids, reverse=True)):
            maker = stray.create_uid
            if stray not in held and maker and not maker._is_public() and stray.id not in kept_by_seed:
                share = self.create({share_field: stray.id, 'owner_user_id': maker.id})
                share._hold_made()
                held |= share.held()

    def _repaired(self, step, *args):
        """Whether *step* ran through; one that fails changes nothing and is reported."""
        try:
            with self.env.cr.savepoint():
                step(*args)
        except Exception:  # noqa: BLE001 - a column the database lacks until the module is upgraded
            _logger.exception('tvbo: a repair of the sharing entries failed and is tried again at the next seed')
            return False
        return True

    @api.model
    @api.private
    def repair(self):
        """Give back what a save, a push or an edit left without a sharing entry: record the parts the saved elements still lack and, once every element could be read, make each study, experiment or model without an entry its maker's draft, the containing kinds first so that a model pushed inside an experiment comes back as its part. A step that fails is tried again at the next seed and stops the adoption; until then what is not recorded stays hidden (:meth:`_stray_ids`)."""
        shares = self.sudo()
        recorded = [shares._repaired(share._hold_made) for share in shares.search([])]
        if all(recorded):
            for share_field in reversed(_TARGET_FIELDS):
                if not shares._repaired(shares._adopt_strays, share_field):
                    break

    @api.model
    @api.private
    def visible_shares_domain(self):
        """Domain on the saved elements the current user may see: the published ones, their own, those shared with them and, for a reviewer, those submitted for review."""
        uid = self.env.uid
        visible = ['|', '|', ('publication_state', '=', 'published'), ('owner_user_id', '=', uid), ('shared_user_ids', 'in', uid)]
        return ['|', ('publication_state', '=', 'in_review'), *visible] if self.env.user.has_group(REVIEWER_GROUP) else visible

    def _record_ids(self, model_name):
        """IDs of the ``model_name`` records these saved elements are made of: the elements themselves and their parts (:meth:`hold`)."""
        share_field = _share_field(model_name)
        parts = self.env['tvbo.share_part'].sudo().search([('share_id', 'in', self.ids), ('res_model', '=', model_name)])
        return (self[share_field].ids if share_field else []) + parts.mapped('res_id')

    @api.model
    @api.private
    def hidden_ids(self):
        """A function that gives, for a model name, the IDs of its records the current user may not see: the saved elements outside :meth:`visible_shares_domain` with their parts, and the strays (:meth:`_stray_ids`). It reads the sharing entries once and each model once, so a walk over many records makes one."""
        saved, hidden = self.sudo().search([]), self.sudo().search(['!', *self.visible_shares_domain()])
        return functools.cache(lambda model_name: {*hidden._record_ids(model_name), *saved._stray_ids(model_name)})

    def _stray_ids(self, model_name):
        """For every saved element, the IDs of the ``model_name`` records that belong to none of them, that the seed did not make and that no administrator added to the library: what a save, a push or an edit left without a sharing entry. Nobody published them, so nobody sees them."""
        return self.env[model_name].sudo().search([('create_uid', '!=', SUPERUSER_ID), ('id', 'not in', [*self._library_ids(model_name), *self._record_ids(model_name)])]).ids

    def _library_ids(self, model_name):
        """IDs of the ``model_name`` records an administrator added to the library (:meth:`curate`)."""
        return self.env['ir.model.data'].sudo().search([('module', '=', _LIBRARY), ('model', '=', model_name)]).mapped('res_id')

    @api.model
    @api.private
    def curate(self, records):
        """Make *records* part of the library: public records without a sharing entry, as the ones the seed made are."""
        self.env['ir.model.data'].sudo()._update_xmlids([{'xml_id': f'{_LIBRARY}.{record._table}_{record.id}', 'record': record, 'noupdate': True} for record in records])

    @api.model
    @api.private
    def visibility_domain(self, model_name):
        """Domain on ``model_name`` that leaves out its :meth:`hidden_ids`."""
        return [('id', 'not in', list(self.hidden_ids()(model_name)))]

    @api.model
    @api.private
    def linkable_domain(self, model_name):
        """Domain on ``model_name`` for the records a name in the current user's record may link: what they may see, without the parts of any element, which belong to that element alone."""
        parts = self.env['tvbo.share_part'].sudo().search([('res_model', '=', model_name)])
        return self.visibility_domain(model_name) + [('id', 'not in', parts.mapped('res_id'))]

    @api.model
    @api.private
    def saved_ids(self, model_name):
        """IDs of the ``model_name`` records someone saved, as an element or as a part of one, whoever may see them."""
        return set(self.sudo().search([])._record_ids(model_name))

    # ---- p2p sharing mutations (owner-driven, instant, no review) ---------
    def share_with_users(self, users):
        """Grant a recordset of users access to this element."""
        self.ensure_one()
        self.write({'shared_user_ids': [(4, u.id) for u in users if u]})
        return True

    def unshare_user(self, user):
        """Revoke a collaborator's access."""
        self.ensure_one()
        self.write({'shared_user_ids': [(3, user.id)]})
        return True

    @api.model
    def _resolve_user(self, login_or_email):
        """Find a user by login or email (case-insensitive), or empty recordset."""
        term = (login_or_email or '').strip()
        if not term:
            return self.env['res.users']
        Users = self.env['res.users'].sudo()
        return Users.search(
            ['|', ('login', '=ilike', term), ('email', '=ilike', term)], limit=1)

    # ------------------------------------------------------------------ #
    # Automated technical validation
    # ------------------------------------------------------------------ #
    @api.private
    def run_technical_validation(self):
        """Run every automated gate and persist a structured report.

        Returns the report dict ``{'passed': bool, 'checks': [...]}``. A check
        marked ``skipped`` does not count against the pass/fail decision (e.g. a
        runnable smoke-test on a node without a simulation runtime installed).
        """
        self.ensure_one()
        from ..controllers.records import validate_record

        kind = self.element_kind
        obj, errors = validate_record(self.target)
        checks = [
            self._vcheck_metadata(kind),
            self._vcheck_schema(errors),
            self._vcheck_references(kind),
            self._vcheck_runnable(kind, obj),
        ]
        passed = all(c['ok'] for c in checks if not c.get('skipped'))
        report = {
            'passed': passed,
            'element': kind,
            'checked_at': fields.Datetime.to_string(fields.Datetime.now()),
            'checks': checks,
        }
        self.write({
            'validation_state': 'passed' if passed else 'failed',
            'validation_report': json.dumps(report, default=str),
            'validation_date': fields.Datetime.now(),
        })
        self._log('validate', validation_ok=passed)
        return report

    def _vcheck_metadata(self, kind):
        """Publication needs a human-readable name, a description and attribution."""
        target = self.target
        problems = []
        name = target.display_name or (getattr(target, 'label', False) or getattr(target, 'name', False))
        if not name or not str(name).strip():
            problems.append('a name/label')
        desc = (getattr(target, 'description', '') or '').strip()
        if len(desc) < 20:
            problems.append('a description of at least 20 characters')
        if kind == 'study' and not (getattr(target, 'citekey', '') or getattr(target, 'doi', '')):
            problems.append('a citation key or DOI')
        if not self.owner_user_id:
            problems.append('an owner (attribution)')
        ok = not problems
        return {
            'id': 'metadata', 'label': 'Metadata completeness', 'ok': ok,
            'detail': 'All required metadata present.' if ok
                      else 'Missing: ' + ', '.join(problems) + '.',
        }

    def _vcheck_schema(self, errors):
        """The schema check, from the *errors* the schema has with the element."""
        if errors:
            preview = self._format_schema_errors(errors)
            return {'id': 'schema', 'label': 'Schema validity', 'ok': False,
                    'detail': 'Does not satisfy the schema: ' + preview}
        return {'id': 'schema', 'label': 'Schema validity', 'ok': True,
                'detail': 'Validates cleanly against the TVBO schema.'}

    def _vcheck_references(self, kind):
        """No referenced building block may be private to another user.

        Publishing an element that embeds someone else's *private* content would leak it, so every saved element it points at must be published or the submitter's own.
        """
        leaked = self._private_foreign_references()
        if leaked is None:
            return {'id': 'references', 'label': 'Reference integrity', 'ok': True, 'skipped': True,
                    'detail': 'No cross-references to check for this element type.'}
        if leaked:
            return {'id': 'references', 'label': 'Reference integrity', 'ok': False,
                    'detail': 'These slots link content that another user has not published: ' + ', '.join(sorted(leaked)) + '.'}
        return {'id': 'references', 'label': 'Reference integrity', 'ok': True,
                'detail': 'All referenced building blocks are public or your own.'}

    def _vcheck_runnable(self, kind, obj):
        """Try a short run of an experiment (``short_run`` of ``tvbo_ui.apart``). Where the server cannot run it, the check is skipped and the reviewer runs it."""
        if kind != 'experiment':
            return {'id': 'runnable', 'label': 'Runnable smoke-test', 'ok': True, 'skipped': True,
                    'detail': 'Not applicable to a %s.' % (kind or 'element')}
        if obj is None:
            return {'id': 'runnable', 'label': 'Runnable smoke-test', 'ok': False,
                    'detail': 'Cannot run: the experiment does not validate.'}
        try:
            with apart.asked_by(f'user {self.owner_user_id.id}', member=True):
                failure = apart.call('short_run', spec=to_dict(obj))
        except ValueError as refusal:
            return {'id': 'runnable', 'label': 'Runnable smoke-test', 'ok': True, 'skipped': True,
                    'detail': 'The server did not run it (%s); run manually.' % refusal}
        if failure:
            return {'id': 'runnable', 'label': 'Runnable smoke-test', 'ok': False,
                    'detail': 'Failed to run: %s' % failure}
        return {'id': 'runnable', 'label': 'Runnable smoke-test', 'ok': True,
                'detail': 'Its model, network and integration ran for ten steps without error.'}

    # ---- validation internals ---------------------------------------------
    def _private_foreign_references(self):
        """The slots of an experiment that link a model another user saved and has not published; ``None`` for a model or a study, which are not checked. A slot is named and never the model in it, whose name is its owner's to show."""
        self.ensure_one()
        if self.element_kind != 'experiment':
            return None
        experiment, shares = self.target, self.sudo()
        unpublished_of_another = [('publication_state', '!=', 'published'), ('owner_user_id', '!=', self.owner_user_id.id)]
        return {slot for slot in ('model', 'dynamics') if shares.search_count([('dynamics_id', 'in', experiment[slot].ids), *unpublished_of_another])}

    def _format_schema_errors(self, errors, limit=4):
        if not isinstance(errors, list):
            return str(errors)
        parts = []
        for err in errors[:limit]:
            loc = '.'.join(str(p) for p in err.get('loc', [])) if isinstance(err, dict) else ''
            msg = err.get('msg', str(err)) if isinstance(err, dict) else str(err)
            parts.append(('%s: %s' % (loc, msg)) if loc else msg)
        more = len(errors) - limit
        if more > 0:
            parts.append('… and %d more' % more)
        return '; '.join(parts)

    def _render_validation_html(self):
        """The last validation report as markup for the reviewer's page. What the checks quote from the submission is text there, never markup."""
        self.ensure_one()
        if not self.validation_report:
            return Markup('<p class="text-muted">Not validated yet.</p>')
        try:
            report = json.loads(self.validation_report)
        except (ValueError, TypeError):
            return Markup('<pre>%s</pre>') % self.validation_report
        rows = []
        for check in report.get('checks', []):
            if check.get('skipped'):
                icon, cls = '⚠︎', 'text-warning'
            elif check.get('ok'):
                icon, cls = '✓', 'text-success'
            else:
                icon, cls = '✗', 'text-danger'
            label = check.get('label', check.get('id', ''))
            rows.append(Markup('<li><span class="%s"><strong>%s %s</strong></span> — %s</li>') % (cls, icon, label, check.get('detail') or ''))
        if report.get('passed'):
            banner = Markup('<p class="text-success"><strong>All automated checks passed.</strong></p>')
        else:
            banner = Markup('<p class="text-danger"><strong>Automated validation failed.</strong> Fix the items below and resubmit.</p>')
        return banner + Markup('<ul>%s</ul>') % Markup('').join(rows)

    # ------------------------------------------------------------------ #
    # Workflow transitions
    # ------------------------------------------------------------------ #
    def submit_for_review(self):
        """Owner action: validate, then queue for peer review if it passes.

        Returns ``{'success': bool, 'state': str, 'report': {...}}``. On a
        validation failure the element stays in ``draft`` and the report holds
        the actionable issues.
        """
        self.ensure_one()
        if self.publication_state == 'in_review':
            return {'success': True, 'state': 'in_review',
                    'report': self._last_report(), 'message': 'Already awaiting review.'}
        if self.publication_state == 'published':
            return {'success': False, 'state': 'published',
                    'message': 'Already published. Withdraw it first to revise.'}
        report = self.run_technical_validation()
        if not report['passed']:
            return {'success': False, 'state': self.publication_state, 'report': report,
                    'message': 'Automated validation failed. Please fix the issues and resubmit.'}
        self.write({'publication_state': 'in_review', 'submitted_date': fields.Datetime.now(), 'review_decision_note': False})
        self._log('submit')
        self._notify_reviewers()
        return {'success': True, 'state': 'in_review', 'report': report,
                'message': 'Submitted for peer review.'}

    def withdraw(self):
        """Owner action: pull a submission or a published element back to draft."""
        self.ensure_one()
        if self.publication_state == 'draft':
            return {'success': True, 'state': 'draft'}
        self._release_reviewers()
        self.write({'publication_state': 'draft'})
        self._log('withdraw')
        return {'success': True, 'state': 'draft'}

    def action_approve(self, note=None):
        """Reviewer action: approve and publish what someone else submitted. The decision is written as the platform, which is the only way a state changes (:meth:`write`)."""
        self._ensure_reviewer()
        for share in self.sudo():
            if share.owner_user_id == self.env.user:
                raise UserError(_('Another reviewer decides on your own submission.'))
            if share.publication_state != 'in_review':
                raise UserError(_('Only submissions awaiting review can be approved.'))
            reason = note or share.review_decision_note
            share._log('approve', note=reason)
            share.write({
                'publication_state': 'published',
                'published_date': fields.Datetime.now(),
                'reviewer_id': self.env.user.id,
                'review_decision_note': False,
            })
            share._release_reviewers()
            share._notify_owner(
                _('Your submission “%s” was approved and is now published.')
                % (share.target.display_name or ''), reason)
        return True

    def action_reject(self, note=None):
        """Reviewer action: send a submission, or an element that is published, back to the owner with required feedback, which the owner reads in their account; a published element leaves the public site."""
        self._ensure_reviewer()
        for share in self.sudo():
            reason = note or share.review_decision_note
            if not reason or not str(reason).strip():
                raise UserError(_('A note is required when requesting changes.'))
            if share.publication_state not in ('in_review', 'published'):
                raise UserError(_('Only a submission awaiting review or a published element can be sent back.'))
            share.write({'publication_state': 'changes_requested', 'reviewer_id': self.env.user.id, 'review_decision_note': reason})
            share._log('reject', note=reason)
            share._release_reviewers()
            share._notify_owner(
                _('A reviewer sent “%s” back to you with a note.')
                % (share.target.display_name or ''), reason)
        return True

    # ---- backend button wrappers (raise so the client shows a dialog) ------
    def button_submit(self):
        self.ensure_one()
        result = self.submit_for_review()
        if not result.get('success'):
            raise UserError(result.get('message') or _('Submission failed.'))
        return True

    def button_approve(self):
        return self.action_approve()

    def button_reject(self):
        """Send back, then show the queue in place of this row, which a reviewer cannot read once it is sent back."""
        self.action_reject()
        return {**self.env['ir.actions.act_window']._for_xml_id('tvbo.action_publication_review'), 'target': 'main'}

    def button_revalidate(self):
        self.ensure_one()
        self._ensure_reviewer()
        if self.publication_state != 'in_review':
            raise UserError(_('Only a submission awaiting review is validated again.'))
        self.sudo().run_technical_validation()
        return True

    def button_open(self):
        """Open the element's page on the website, where a reviewer reads what was submitted."""
        self.ensure_one()
        self.check_access('read')
        return {'type': 'ir.actions.act_url', 'url': self.page_url(), 'target': 'new'}

    # ------------------------------------------------------------------ #
    # Notifications / audit
    # ------------------------------------------------------------------ #
    def _ensure_reviewer(self):
        if self.env.su:
            return
        if not self.env.user.has_group(REVIEWER_GROUP):
            raise UserError(_('Only reviewers can decide on publication requests.'))

    def _reviewers(self):
        group = self.env.ref(REVIEWER_GROUP, raise_if_not_found=False)
        # Odoo 19: ``all_user_ids`` is the transitive membership (direct members
        # PLUS everyone who inherits the group via implication, e.g. admins from
        # base.group_system). ``user_ids`` alone would miss inherited reviewers.
        return group.all_user_ids if group else self.env['res.users']

    def _log(self, action, note=None, validation_ok=None):
        self.ensure_one()
        self.env['tvbo.publication_review'].sudo().create({
            'share_id': self.id,
            'action': action,
            'actor_id': self.env.uid,
            'note': note or False,
            'validation_ok': validation_ok,
        })

    def _last_report(self):
        try:
            return json.loads(self.validation_report) if self.validation_report else {}
        except (ValueError, TypeError):
            return {}

    def _notify_reviewers(self):
        """Post a message and drop a to-do activity in each reviewer's inbox."""
        try:
            self.message_post(body=_('Submitted for peer review by %s.') % self.owner_user_id.name)
        except Exception:  # noqa: BLE001
            pass
        for reviewer in (self._reviewers() - self.owner_user_id)[:25]:
            try:
                self.activity_schedule(
                    'mail.mail_activity_data_todo', user_id=reviewer.id,
                    summary=_('Review publication request'),
                    note=_('%s submitted “%s” for publication.') % (
                        self.owner_user_id.name, self.target.display_name or ''))
            except Exception:  # noqa: BLE001 - mail infra optional
                break

    def _notify_owner(self, subject, note):
        """Tell the owner alone: a message in the chatter would keep the element's name for every reviewer."""
        try:
            self.message_notify(subject=subject, body=Markup('<p>%s</p>') % subject + (Markup('<p>%s</p>') % note if note else ''), partner_ids=self.owner_user_id.partner_id.ids)
        except Exception:  # noqa: BLE001 - mail infra optional
            pass

    def _release_reviewers(self):
        """Delete the to-dos of this row, done ones too, and unsubscribe its followers, the reviewers a submission was assigned to: an activity stores the row's name as it was for whoever last changed the row, and a follower is mailed that name with every message and may post on a row they cannot read."""
        self.with_context(active_test=False).activity_ids.unlink()
        self.message_follower_ids.unlink()

    # ------------------------------------------------------------------ #
    # Deletion
    # ------------------------------------------------------------------ #
    @api.private
    def delete_elements(self):
        """Delete the saved elements of these rows, each with its parts (``SavedElement.unlink``). Removing an element cascades to its share row and part rows."""
        for share in self:
            share.target.unlink()

    @api.model_create_multi
    def create(self, vals_list):
        """Nobody follows a new sharing entry: Odoo would subscribe a maker who is on staff, and the followers of a row are the reviewers its submission was assigned to."""
        return super(ModelShare, self.with_context(mail_create_nosubscribe=True)).create(vals_list)

    def write(self, vals):
        """Outside the platform's own code, which acts as superuser, only a reviewer's note is written: a row keeps its element, owner and collaborators, and its state changes through the workflow methods, which check who decides and log each decision."""
        if not self.env.su and vals.keys() - {'review_decision_note'}:
            raise AccessError(_('Only the workflow changes a sharing entry: submit, withdraw, approve or send back.'))
        return super().write(vals)

    def unlink(self):
        """A sharing entry that is deleted takes its element along unless that is published."""
        shares = self.exists()
        shares.check_access('unlink')
        shares.filtered(lambda share: share.publication_state != 'published').delete_elements()
        return super(ModelShare, shares.exists()).unlink()


class SharePart(models.Model):
    _name = 'tvbo.share_part'
    _description = "A record made for a saved element, which is seen where that element is"

    share_id = fields.Many2one('tvbo.model_share', required=True, ondelete='cascade', index=True)
    res_model = fields.Char(required=True, index=True)
    res_id = fields.Integer(required=True)

    @api.private
    def records(self):
        """The records these rows name, one recordset per model the registry still has."""
        return [self.env[model].sudo().browse(rows.mapped('res_id')) for model, rows in self.grouped('res_model').items() if model in self.env]

    @api.private
    def gone(self):
        """Those of these rows whose record no longer exists."""
        existing = {(records._name, rec_id) for records in self.records() for rec_id in records.exists().ids}
        return self.filtered(lambda part: (part.res_model, part.res_id) not in existing)


class PublicationReview(models.Model):
    """Append-only audit trail: one row per publication-workflow action."""
    _name = 'tvbo.publication_review'
    _description = 'Publication workflow audit-trail entry'
    _order = 'create_date desc, id desc'

    share_id = fields.Many2one(
        'tvbo.model_share', string='Submission', required=True,
        ondelete='cascade', index=True)
    action = fields.Selection([
        ('validate', 'Validation run'),
        ('submit', 'Submitted for review'),
        ('approve', 'Approved & published'),
        ('reject', 'Changes requested'),
        ('withdraw', 'Withdrawn'),
    ], required=True, string='Action')
    actor_id = fields.Many2one(
        'res.users', string='By', ondelete='set null',
        default=lambda self: self.env.uid, index=True,
        help='Who acted; empty once that user was deleted.')
    note = fields.Text(string='Note')
    validation_ok = fields.Boolean(string='Validation passed')


class Users(models.Model):
    _inherit = 'res.users'

    def unlink(self):
        """A deleted user's elements that are not published go with them; the published ones stay, without an owner."""
        self.check_access('unlink')
        self.env['tvbo.model_share'].sudo().search([('owner_user_id', 'in', self.ids), ('publication_state', '!=', 'published')]).unlink()
        return super().unlink()


class SavedElement(models.AbstractModel):
    """Methods only: a field added to a schema entity would show up in the record's YAML."""
    _name = 'tvbo.saved_element'
    _description = 'A record a user can save as their own'

    def _take_over(self, record):
        """Hold what *record*, of the same model, holds, and nothing else. A number *record* was not given stays not given, which Odoo would write as 0."""
        fields = {name: field for name, field in self._fields.items() if field.store and not field.compute and name not in models.MAGIC_COLUMNS}
        self.write({name: field.convert_to_write(record[name], record) for name, field in fields.items()})
        store_as_given(self, dict.fromkeys(unset_fields(record)))

    def unlink(self):
        """Delete these elements with the records made for them (``ModelShare.hold``), all of it or nothing: a part left behind would have lost its sharing entry."""
        parts = self.env['tvbo.model_share'].sudo().search([(_share_field(self._name), 'in', self.ids)]).part_ids.records()
        with self.env.cr.savepoint():
            done = super().unlink()
            for records in parts:
                records.exists().unlink()
        return done


class SimulationExperiment(models.Model):
    _name = 'tvbo.simulation_experiment'
    _inherit = ['tvbo.simulation_experiment', 'tvbo.saved_element']


class Study(models.Model):
    _name = 'tvbo.study'
    _inherit = ['tvbo.study', 'tvbo.saved_element']


class Dynamics(models.Model):
    _name = 'tvbo.dynamics'
    _inherit = ['tvbo.dynamics', 'tvbo.saved_element']

    def _saved_model_children(self):
        """The child records an owner makes for a model, parents before nested. The coupling inputs are not among them, since a model may link them from the library."""
        self.ensure_one()
        children = [self.parameters, self.derived_parameters, self.state_variables, self.derived_variables, self.functions]
        domains = self.parameters.mapped('domain') | self.state_variables.mapped('domain')
        return [*children, domains, self.env['tvbo.equation'].union(*(records.mapped('equation') for records in children))]

