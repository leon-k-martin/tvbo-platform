# -*- coding: utf-8 -*-
"""The configurator's sudo routes reach generated schema models only and hide other people's drafts, only administrators reach the schema models in the backend, and generated fields leave Odoo's record API alone.

Run: ``odoo -u tvbo --test-enable --test-tags /tvbo --stop-after-init``
"""
from odoo.exceptions import AccessError
from odoo.tests import tagged
from odoo.tests.common import HttpCase, new_test_user
from odoo.tools import mute_logger

from odoo.addons.tvbo.models.ingest import SCHEMA_MODELS, _close_backend

PLATFORM_CLASSES = ('ApiKey', 'ModelShare', 'PublicationReview')


@tagged('post_install', '-at_install')
class TestSchemaScope(HttpCase):

    def _get(self, path):
        self.env.flush_all()
        return self.url_open(path, timeout=120)

    def test_public_routes_refuse_platform_models(self):
        for name in PLATFORM_CLASSES:
            for path in (f'/tvbo/api/configurator/instances/{name}', f'/tvbo/api/configurator/instances/{name}/1'):
                self.assertEqual(self._get(path).status_code, 404, path)

    def test_create_route_needs_kg_edit_rights(self):
        new_test_user(self.env, login='scope_portal', groups='base.group_portal')
        self.authenticate('scope_portal', 'scope_portal')
        for name in PLATFORM_CLASSES:
            result = self.make_jsonrpc_request(f'/tvbo/api/configurator/instances/{name}', {'data': {'name': 'probe'}})
            self.assertIn('No DB model', result.get('error', ''), name)
        result = self.make_jsonrpc_request('/tvbo/api/configurator/instances/Dynamics', {'data': {'name': 'portal_probe'}})
        self.assertFalse(result['success'])
        self.assertFalse(self.env['tvbo.dynamics'].search([('name', '=', 'portal_probe')]))

    def test_what_a_reviewer_adds_to_the_library_is_public(self):
        new_test_user(self.env, login='scope_reviewer', groups='base.group_user,tvbo.group_tvbo_reviewer')
        self.authenticate('scope_reviewer', 'scope_reviewer')
        owner = new_test_user(self.env, login='scope_drafter', groups='base.group_portal')
        draft = self.env['tvbo.dynamics'].create({'name': 'scope_private_base'})
        self.env['tvbo.model_share'].create({'dynamics_id': draft.id, 'owner_user_id': owner.id})
        result = self.make_jsonrpc_request('/tvbo/api/configurator/instances/Dynamics', {'data': {'name': 'library_probe', 'derived_from_model': draft.id}})
        self.assertTrue(result['success'], result)
        self.assertFalse(self.env['tvbo.dynamics'].browse(result['id']).derived_from_model, 'a library record links no draft of someone else')
        self.authenticate(None, None)
        self.assertEqual(self._get(f'/tvbo/api/configurator/instances/Dynamics/{result["id"]}').status_code, 200)

    def test_detail_stays_inside_the_schema(self):
        dyn = self.env['tvbo.dynamics'].create({'name': 'scope_probe'})
        for path in (f'/tvbo/api/configurator/instances/Dynamics/{dyn.id}', f'/tvbo/api/configurator/dynamics/{dyn.id}'):
            response = self._get(path)
            self.assertEqual(response.status_code, 200, path)
            data = response.json()['data']
            self.assertEqual(data['name'], 'scope_probe', path)
            self.assertFalse({'create_uid', 'write_uid'} & data.keys(), path)

    def test_drafts_are_hidden_from_everyone_but_their_owner(self):
        owner = new_test_user(self.env, login='scope_owner', groups='base.group_portal')
        draft = self.env['tvbo.dynamics'].create({'name': 'scope_draft'})
        self.env['tvbo.model_share'].create({'dynamics_id': draft.id, 'owner_user_id': owner.id})
        paths = (
            '/tvbo/api/configurator/instances/Dynamics?q=scope_draft',
            f'/tvbo/api/configurator/instances/Dynamics/{draft.id}',
            '/tvbo/api/configurator/dynamics',
            f'/tvbo/api/configurator/dynamics/{draft.id}',
            f'/tvbo/api/kg/dynamics/{draft.id}',
        )
        for path in paths:
            self.assertNotIn(b'scope_draft', self._get(path).content, path)
        self.authenticate('scope_owner', 'scope_owner')
        for path in paths:
            self.assertIn(b'scope_draft', self._get(path).content, path)

    def test_bundle_of_another_users_draft_is_not_found(self):
        owner = new_test_user(self.env, login='bundle_owner', groups='base.group_portal')
        draft = self.env['tvbo.simulation_experiment'].create({'record_id': 1, 'label': 'bundle_draft'})
        self.env['tvbo.model_share'].create({'experiment_id': draft.id, 'owner_user_id': owner.id})
        path = f'/tvbo/api/configurator/experiment/{draft.id}/bundle'
        self.assertEqual(self._get(path).status_code, 404)
        self.authenticate('bundle_owner', 'bundle_owner')
        self.assertNotEqual(self._get(path).status_code, 404)

    @mute_logger('odoo.addons.base.models.ir_model')
    def test_only_administrators_reach_the_schema_models_in_the_backend(self):
        """Reviewers, and with them all staff, read and save through the platform's pages, which apply the visibility rule, so no draft is read through the backend, not even with an access right an older addon left in the database."""
        reviewer = new_test_user(self.env, login='kg_reviewer', groups='base.group_user,tvbo.group_tvbo_reviewer')
        self.env['ir.model.access'].create({'name': 'left by an older addon', 'model_id': self.env['ir.model']._get_id('tvbo.dynamics'), 'group_id': self.env.ref('base.group_user').id, 'perm_read': True})
        _close_backend(self.env)
        Model = self.env['tvbo.dynamics'].with_user(reviewer)
        with self.assertRaises(AccessError):
            Model.search([], limit=1)
        with self.assertRaises(AccessError):
            Model.create({'name': 'probe'})
        self.assertNotIn(self.env.ref('tvbo.menu_tvbo_database').id, self.env['ir.ui.menu'].with_user(reviewer)._visible_menu_ids())
        administrator = new_test_user(self.env, login='kg_administrator', groups='base.group_system')
        self.env['tvbo.dynamics'].with_user(administrator).create({'name': 'administrator_probe'})

    def test_generated_fields_leave_the_record_api_alone(self):
        """No generated field may shadow a method or attribute of Odoo's records, as a slot named ``env`` once did."""
        record_api = type(self.env['base'])
        own_fields = set(self.env['base']._fields)
        clashes = sorted(f'{model}.{name}' for model in SCHEMA_MODELS for name in self.env[model]._fields if name not in own_fields and hasattr(record_api, name))
        self.assertEqual(clashes, [])
