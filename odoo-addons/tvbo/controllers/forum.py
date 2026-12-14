# -*- coding: utf-8 -*-
"""Forum entry points: a friendly signed-out /ask, the topic-type field, posts about ontology terms, and the maintainers' decision on a proposal.

Odoo routes ``/forum/<forum>/ask`` with ``auth="user"``. When an anonymous visitor opens it, Odoo raises ``SessionExpiredException`` and its handler builds the /web/login redirect through ``request.env['ir.http']`` — but ``request.env`` is already gone at that point, so the visitor gets a raw 500 instead of a login screen. The forum UI hides the button from signed-out users, yet the URL is still reachable by shared link, bookmark or crawler.

Re-declaring the route as ``auth="public"`` and redirecting explicitly keeps the same destination without relying on the broken error path.

The create/save overrides carry ``topic_type`` from the post form onto the record; see models/forum.py for why a single forum needs it.

An ontology term's page opens the form as ``/ask?intent=<intent>&term=<IRI>``: the form then names the term, starts in the kind the intent asks for, and holds a title and an outline to fill in; the post it creates links to the term.
"""

from werkzeug.exceptions import BadRequest, NotFound

from odoo import http
from odoo.http import request
from odoo.addons.website_forum.controllers.website_forum import WebsiteForum
from odoo.addons.tvbo.models.forum import TOPIC_TYPES, ontology_term

INTENTS = {'change': ('proposal', '{label}: '), 'new': ('proposal', 'New term under {label}: '), 'question': ('question', '{label}: ')}
"""What a term page's buttons ask the form for: the kind of topic, and the title to start from."""


def prefill(intent, iri):
    """The values that start the post form for *intent* (:data:`INTENTS`) about the term *iri*; a new term without *iri* has no broader term."""
    term = ontology_term(iri)
    if intent not in INTENTS or not (term or intent == 'new'):
        return {}
    topic_type, title = INTENTS[intent]
    return {
        'topic_type': topic_type,
        'term': term,
        'post_name': title.format(label=term['label']) if term else 'New term: ',
        'question_content': str(request.env['ir.qweb']._render('tvbo.forum_post_outline', {'intent': intent, 'term': term})),  # plain text, so the form escapes it once into its textarea
    }


class TvboWebsiteForum(WebsiteForum):

    # sitemap=False keeps this login-only redirect out of sitemap.xml
    @http.route(['/forum/<model("forum.forum"):forum>/ask'], type='http', auth="public",
                website=True, sitemap=False)
    def forum_post(self, forum, intent=None, term=None, **post):
        if request.env.user._is_public():
            return request.redirect_query('/web/login', {'redirect': request.httprequest.full_path})
        response = super().forum_post(forum, **post)
        if response.is_qweb:
            response.qcontext.update(prefill(intent, term))
        return response

    @http.route()
    def post_create(self, forum, post_parent=None, **post):
        topic_type = post.get('topic_type')
        # Odoo builds the create() values itself, so the form's choices ride in on context defaults
        if not post_parent and topic_type in TOPIC_TYPES:
            request.update_context(default_topic_type=topic_type)
        if not post_parent and ontology_term(post.get('term')):
            request.update_context(default_term_iri=post['term'])
        return super().post_create(forum, post_parent=post_parent, **post)

    @http.route()
    def post_save(self, forum, post, **kwargs):
        response = super().post_save(forum, post, **kwargs)
        topic_type = kwargs.get('topic_type')
        if not post.parent_id and topic_type in TOPIC_TYPES and post.can_edit and post.proposal_state == 'open':  # a decided proposal keeps its kind, so its decision stays on show
            post.topic_type = topic_type
        return response

    @http.route('/forum/<model("forum.forum"):forum>/post/<model("forum.post"):post>/decision', type='http', auth="user", methods=['POST'], website=True)
    def post_decision(self, forum, post, proposal_state=None, change_url='', **kwargs):
        """Record the tvbo maintainers' decision on a proposal in *forum*; 404 for any other post, 400 for an unknown decision, and the model refuses it from anyone but the maintainers."""
        if post.forum_id != forum or post.parent_id or post.topic_type != 'proposal':
            raise NotFound()
        if proposal_state not in post._fields['proposal_state'].get_values(request.env):
            raise BadRequest()
        post.write({'proposal_state': proposal_state, 'change_url': change_url.strip() or False})
        return request.redirect(post.website_url)
