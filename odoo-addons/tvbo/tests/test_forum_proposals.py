# -*- coding: utf-8 -*-
"""Proposals for the ontology in the community forum: a term's page lists the topics about it and starts new ones filled in with the term, and only the tvbo maintainers record a decision."""
import re
from html import unescape

from odoo import http
from odoo.exceptions import AccessError
from odoo.tests import tagged
from odoo.tests.common import HttpCase, new_test_user

from ..models.forum import ontology_term

TERM = 'https://w3id.org/tvbo/Dynamics'
CHANGE = 'https://github.com/virtual-twin/tvbo/pull/1'


@tagged('post_install', '-at_install')
class TestForumProposals(HttpCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.forum = cls.env.ref('tvbo.forum_community')
        cls.label = ontology_term(TERM)['label']
        cls.member = new_test_user(cls.env, login='proposer', groups='base.group_portal', email='proposer@example.org', karma=100)
        cls.maintainer = new_test_user(cls.env, login='maintainer', groups='base.group_user,tvbo.group_tvbo_reviewer', email='maintainer@example.org', karma=100)

    def _page(self, path):
        self.env.flush_all()
        response = self.url_open(path, timeout=120)
        self.assertEqual(response.status_code, 200, path)
        return response.text

    def _post(self, path, **data):
        self.env.flush_all()
        response = self.url_open(path, data={'csrf_token': http.Request.csrf_token(self), **data}, timeout=120)
        self.assertEqual(response.status_code, 200, path)
        return response

    def test_a_terms_page_starts_a_proposal_filled_in_with_the_term(self):
        self.authenticate('proposer', 'proposer')
        page = self._page('/ontology/Dynamics')
        self.assertIn('id="tab-discussion"', page)
        self.assertIn('Propose a narrower term', page, 'Dynamics is a class, so a narrower term can be proposed under it')
        ask = unescape(re.search(r'href="([^"]*intent=change[^"]*)"', page)[1])
        form = self._page(ask)
        self.assertIn(f'name="term" value="{TERM}"', form)
        self.assertIn(f'value="{self.label}: "', form)
        self.assertRegex(form, r'value="proposal"\s+checked')
        self.assertIn('<strong>Proposed change:</strong>', unescape(form))

    def test_a_proposal_names_its_term_and_the_terms_page_lists_it(self):
        before = self.env['forum.post'].search_count([('term_iri', '=', TERM), ('parent_id', '=', False)])
        self.authenticate('proposer', 'proposer')
        self._post(f'/forum/{self.forum.id}/new', post_name='Dynamics: name the time unit', content='<p>Say which unit time has.</p>', topic_type='proposal', term=TERM)
        self._post(f'/forum/{self.forum.id}/new', post_name='A link to elsewhere', content='<p>Not a TVB-O term.</p>', topic_type='proposal', term='https://example.org/Dynamics')
        Post = self.env['forum.post']
        proposal = Post.search([('name', '=', 'Dynamics: name the time unit')])
        self.assertEqual((proposal.topic_type, proposal.term_iri, proposal.term_label, proposal.proposal_state), ('proposal', TERM, self.label, 'open'))
        self.assertFalse(Post.search([('name', '=', 'A link to elsewhere')]).term_iri, 'an IRI outside the ontology is not linked')
        page = self._page('/ontology/Dynamics')
        self.assertIn(f'Discussion ({before + 1})', page)
        self.assertIn('Dynamics: name the time unit', page)
        self.assertIn('About the ontology term', self._page(proposal.website_url))

    def test_only_the_maintainers_decide_on_a_proposal(self):
        proposal = self.env['forum.post'].with_user(self.member).create({'forum_id': self.forum.id, 'name': 'Dynamics: a new parent', 'content': '<p>Why.</p>', 'topic_type': 'proposal', 'term_iri': TERM})
        with self.assertRaises(AccessError):
            proposal.with_user(self.member).write({'proposal_state': 'accepted'})
        with self.assertRaises(AccessError):
            self.env['forum.post'].with_user(self.member).with_context(default_proposal_state='accepted').create({'forum_id': self.forum.id, 'name': 'Self-accepted', 'content': '<p>No.</p>'})
        self.authenticate('proposer', 'proposer')
        self.assertNotIn('Save the decision', self._page(proposal.website_url))
        self.authenticate('maintainer', 'maintainer')
        self.assertIn('Save the decision', self._page(proposal.website_url))
        self._post(f'/forum/{self.forum.id}/post/{proposal.id}/decision', proposal_state='accepted', change_url=CHANGE)
        proposal.invalidate_recordset()
        self.assertEqual((proposal.proposal_state, proposal.change_url), ('accepted', CHANGE))
        thread = self._page(proposal.website_url)
        self.assertIn('Accepted by the tvbo maintainers', thread)
        self.assertIn(f'href="{CHANGE}"', thread)
        self.assertIn('Accepted', self._page('/ontology/Dynamics'))
