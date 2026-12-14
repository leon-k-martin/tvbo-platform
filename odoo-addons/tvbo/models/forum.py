# -*- coding: utf-8 -*-
"""One forum whose posts carry their own kind.

Odoo separates Q&A from open discussion by creating two ``forum.forum`` records, which is what puts a room picker in front of ``/forum``. TVBO runs a single forum in ``discussions`` mode — so a thread can go back and forth as often as it needs — and moves the distinction onto the post itself: a Question can have one reply accepted as the answer, a Discussion simply stays open. Odoo's ``/forum`` controller redirects straight to the forum as soon as only one is active, so collapsing the rooms is what removes the gate.

A third kind, the Proposal, asks for a new ontology term or a change to one: the community replies and votes, and the tvbo maintainers record a decision with a link to the change. Any topic can name the TVB-O term it is about, and that term's page lists it.
"""

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, ValidationError
from odoo.fields import Domain

from .. import term_resolver

TOPIC_TYPES = ('question', 'discussion', 'proposal')

# ?filters=… values that narrow the index to a single kind of topic.
FILTER_TOPIC_TYPES = {'questions': 'question', 'discussions': 'discussion', 'proposals': 'proposal'}

DECISION_FIELDS = ('proposal_state', 'change_url')

RETIRED_FORUM_XMLIDS = ('website_forum.forum_help', 'tvbo.forum_help')


def ontology_term(iri):
    """The TVB-O term *iri* as :func:`term_resolver.about` gives it, or a false value for no IRI or one outside TVB-O."""
    return iri and term_resolver.about(term_resolver.ontology_graph(), iri)


class ForumForum(models.Model):
    _inherit = 'forum.forum'

    @api.model
    def _tvbo_retire_split_forums(self):
        """Fold Odoo's demo forum and the pre-merge Help room into the single TVBO forum, carrying their posts and tags across before archiving them.

        Runs from data/forum_data.xml on every ``-u tvbo`` and no-ops once the retired xmlids are gone, so a fresh database never creates them.
        """
        unified = self.env.ref('tvbo.forum_community', raise_if_not_found=False)
        if not unified:
            return
        retired = self.browse([
            forum.id for xmlid in RETIRED_FORUM_XMLIDS
            if (forum := self.env.ref(xmlid, raise_if_not_found=False)) and forum != unified
        ])
        if not retired:
            return

        posts = self.env['forum.post'].sudo().with_context(active_test=False).search(
            [('forum_id', 'in', retired.ids)])
        posts.forum_id = unified

        Tag = self.env['forum.tag'].sudo()
        for tag in Tag.search([('forum_id', 'in', retired.ids)]):
            # forum.tag is unique on (name, forum_id), so a same-named tag on the survivor absorbs this one
            twin = Tag.search(
                [('forum_id', '=', unified.id), ('name', '=ilike', tag.name)], limit=1)
            if twin:
                twin.post_ids |= tag.post_ids
                tag.unlink()
            else:
                tag.forum_id = unified

        retired.sudo().active = False


class ForumPost(models.Model):
    _inherit = 'forum.post'

    topic_type = fields.Selection(
        [('question', 'Question'), ('discussion', 'Discussion'), ('proposal', 'Proposal')],
        string='Topic Type', default='question', required=True, index=True,
        help='Question: one reply can be accepted as the answer. '
             'Discussion: an open thread with nothing to accept. '
             'Proposal: a new ontology term or a change to one, which the tvbo maintainers accept or decline.')
    term_iri = fields.Char('Ontology term', index=True, help='The TVB-O term the topic is about; the term\'s page lists the topic.')
    term_label = fields.Char(compute='_compute_term')
    term_url = fields.Char(compute='_compute_term')
    proposal_state = fields.Selection(
        [('open', 'Open'), ('accepted', 'Accepted'), ('declined', 'Declined')],
        string='Decision', default='open', required=True, copy=False,
        help='What the tvbo maintainers decided on a proposal; only Publication Reviewers set it.')
    change_url = fields.Char('Change', copy=False, help='The pull request or release of tvbo that made an accepted change.')

    @api.depends('term_iri')
    def _compute_term(self):
        for post in self:
            term = ontology_term(post.term_iri)
            post.term_label = term and term['label']
            post.term_url = term and term['url']

    @api.constrains('change_url')
    def _check_change_url(self):
        if any(post.change_url and not post.change_url.startswith(('https://', 'http://')) for post in self):
            raise ValidationError(_('The change must be a web address (https://…).'))

    def _check_decision_rights(self, names):
        """Refuse to set the fields *names* when they hold a decision on a proposal and the user is not one of the tvbo maintainers (Publication Reviewers)."""
        if not self.env.su and any(key in names for key in DECISION_FIELDS) and not self.env.user.has_group('tvbo.group_tvbo_reviewer'):
            raise AccessError(_('Only the tvbo maintainers decide on a proposal.'))

    @api.model_create_multi
    def create(self, vals_list):
        defaults = {key.removeprefix('default_') for key in self.env.context if key.startswith('default_')}
        for vals in vals_list:
            self._check_decision_rights({*vals, *defaults})
            if vals.get('parent_id'):
                vals['topic_type'] = self.browse(vals['parent_id']).sudo().topic_type
        return super().create(vals_list)

    def write(self, vals):
        self._check_decision_rights(vals)
        if vals and set(vals) <= set(DECISION_FIELDS):
            return super(ForumPost, self.sudo()).write(vals)  # the maintainers' group stands in for the karma Odoo asks to edit another's post
        return super().write(vals)

    @api.model
    def _search_get_detail(self, website, order, options):
        """Add a filter per kind of topic, and keep solved/unsolved to questions — a thread with nothing to accept is not an unsolved problem."""
        detail = super()._search_get_detail(website, order, options)
        filters = options.get('filters')
        topic_type = FILTER_TOPIC_TYPES.get(filters) or ('question' if filters in ('solved', 'unsolved') else None)
        if topic_type:
            detail['base_domain'] = detail['base_domain'] + [Domain('topic_type', '=', topic_type)]
        return detail
