# -*- coding: utf-8 -*-
"""HTTP tests for the shared editor's page and its calls (controllers/ui.py)."""
import json

from odoo.tests import tagged
from odoo.tests.common import HttpCase, new_test_user

from ..controllers.ui import connection


@tagged('post_install', '-at_install')
class TestEditor(HttpCase):

    def _call(self, method, **params):
        response = self.url_open(f'/tvbo/ui/{method}', data=json.dumps(params), headers={'Content-Type': 'application/json'})
        return response.status_code, response.json()

    def test_a_visitor_opens_the_editor_and_its_bundle(self):
        page = self.url_open('/tvbo/configurator')
        self.assertEqual(page.status_code, 200)
        self.assertIn('<tvbo-workspace', page.text)
        self.assertIn('login="/web/login?redirect=%2Ftvbo%2Fconfigurator%3Fdynamics%3D1"', self.url_open('/tvbo/configurator?dynamics=1').text)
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

    def test_it_writes_the_report_but_runs_nothing_and_refuses_code_of_the_visitor(self):
        self.assertEqual(self._call('capabilities'), (200, []))
        self.assertEqual(self._call('run', spec={})[0], 404)
        starter = self._call('starter')[1]
        status, report = self._call('render', spec=starter, format='markdown')
        self.assertEqual(status, 200)
        self.assertIn('Generic2dOscillator', report)
        status, answer = self._call('render', spec={**starter, 'functions': {'f': {'name': 'f', 'callable': {'module': 'os', 'name': 'getcwd'}}}}, format='markdown')
        self.assertEqual(status, 400)
        self.assertIn('functions/f/callable/module', answer['detail'])

    def test_one_connection_is_one_visitor(self):
        for address, told in (('1.2.3.4', '1.2.3.4'), ('::ffff:1.2.3.4', '1.2.3.4'), ('2001:db8:1:2:3::4', '2001:db8:1:2::/64'), ('1.2.3.4:55', '1.2.3.4:55'), ('', '')):
            self.assertEqual(connection(address), told)

    def test_someone_signed_in_can_save(self):
        new_test_user(self.env, login='ui_member', groups='base.group_portal')
        self.authenticate('ui_member', 'ui_member')
        self.assertEqual(self._call('capabilities'), (200, ['push']))
        self.assertNotIn('login=', self.url_open('/tvbo/configurator').text.split('<tvbo-workspace')[1].split('>')[0])
