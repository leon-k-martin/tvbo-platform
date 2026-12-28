# -*- coding: utf-8 -*-
"""The public routes that read under sudo reach generated schema models only and hide other people's drafts, only administrators reach the schema models in the backend, and generated fields leave Odoo's record API alone.

Run: ``odoo -u tvbo --test-enable --test-tags /tvbo --stop-after-init``
"""
from odoo.exceptions import AccessError
from odoo.tests import tagged
from odoo.tests.common import HttpCase, new_test_user
from odoo.tools import mute_logger

from odoo.addons.tvbo.models.ingest import SCHEMA_MODELS, _close_backend


@tagged('post_install', '-at_install')
class TestSchemaScope(HttpCase):

    def _get(self, path):
        self.env.flush_all()
        return self.url_open(path, timeout=120)

    def test_public_routes_refuse_platform_models(self):
        for name in ('api_key', 'model_share', 'publication_review'):
            for path in (f'/tvbo/kg/{name}/1', f'/tvbo/kg/{name}/1/json', f'/tvbo/kg/{name}/1/yaml'):
                self.assertEqual(self._get(path).status_code, 404, path)

    def test_a_record_is_read_inside_the_schema(self):
        dyn = self.env['tvbo.dynamics'].create({'name': 'scope_probe'})
        response = self._get(f'/tvbo/kg/dynamics/{dyn.id}/json')
        self.assertEqual((response.status_code, response.json()['name']), (200, 'scope_probe'))
        self.assertFalse({'create_uid', 'write_uid'} & response.json().keys())

    def test_drafts_are_hidden_from_everyone_but_their_owner(self):
        owner = new_test_user(self.env, login='scope_owner', groups='base.group_portal')
        draft = self.env['tvbo.dynamics'].create({'name': 'scope_draft'})
        experiment = self.env['tvbo.simulation_experiment'].create({'record_id': 1, 'label': 'scope_draft'})
        self.env['tvbo.model_share'].create([{'dynamics_id': draft.id, 'owner_user_id': owner.id}, {'experiment_id': experiment.id, 'owner_user_id': owner.id}])
        pages = [f'/tvbo/kg/dynamics/{draft.id}{view}' for view in ('', '/json', '/yaml', '/report')] + [f'/tvbo/kg/experiment/{experiment.id}/bundle']
        for path in pages:
            self.assertEqual(self._get(path).status_code, 404, path)
        self.assertNotIn(b'scope_draft', self._get(f'/tvbo/api/kg/dynamics/{draft.id}').content)
        self.authenticate('scope_owner', 'scope_owner')
        for path in pages[:3] + pages[4:]:
            self.assertNotEqual(self._get(path).status_code, 404, path)
        self.assertIn(b'scope_draft', self._get(f'/tvbo/api/kg/dynamics/{draft.id}').content)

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
