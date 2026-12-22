# -*- coding: utf-8 -*-
"""HTTP tests for the shared editor's page and its calls (controllers/ui.py)."""
import json
from unittest import skipUnless
from unittest.mock import patch

from odoo.tests import tagged
from odoo.tests.common import HttpCase

from odoo.addons.tvbo.controllers import ui


@tagged('post_install', '-at_install')
@skipUnless(ui.available(), 'tvbo_ui is not installed')
class TestEditor(HttpCase):

    def _call(self, method, **params):
        response = self.url_open(f'/tvbo/ui/{method}', data=json.dumps(params), headers={'Content-Type': 'application/json'})
        return response.status_code, response.json()

    def test_a_visitor_opens_the_editor_and_its_bundle(self):
        page = self.url_open('/tvbo/ui')
        self.assertEqual(page.status_code, 200)
        self.assertIn('<tvbo-workspace', page.text)
        bundle = self.url_open('/tvbo/ui/static/index.js')
        self.assertEqual((bundle.status_code, bundle.headers['Content-Type'].split(';')[0]), (200, 'text/javascript'))
        self.assertEqual(self.url_open('/tvbo/ui/static/%2e%2e/host.py').status_code, 404)

    def test_it_lists_opens_and_checks_records(self):
        status, models = self._call('search', cls='Dynamics', query='JansenRit')
        self.assertEqual(status, 200)
        status, record = self._call('get', ref=models[0])
        self.assertEqual(status, 200)
        self.assertTrue(record['state_variables'])
        self.assertTrue(self._call('validate', spec={'id': 1, 'dynamics': record})[1]['ok'])

    def test_it_does_not_compute_from_what_a_visitor_wrote(self):
        self.assertEqual(self._call('capabilities'), (200, []))
        for method in ('evaluate', 'run', 'push'):
            self.assertEqual(self._call(method, spec={})[0], 404)
        status, answer = self._call('render', spec={'id': 1}, format='markdown')
        self.assertEqual(status, 400)
        self.assertIn('only YAML', answer['detail'])

    def test_the_builder_links_to_it_only_where_it_is_installed(self):
        link = '/tvbo/ui?experiment=3'
        self.assertIn(link, self.url_open('/tvbo/configurator?experiment=3').text)
        with patch.object(ui.importlib.util, 'find_spec', return_value=None):
            self.assertNotIn(link, self.url_open('/tvbo/configurator?experiment=3').text)
            self.assertEqual(self.url_open('/tvbo/ui').status_code, 404)
