# -*- coding: utf-8 -*-
"""Backend tests for platform-only model ownership & sharing.

These run against the ORM (no live HTTP stack needed):

    odoo -u tvbo --test-enable --test-tags /tvbo --stop-after-init
"""
import json
from unittest.mock import Mock, patch

import psycopg2

from odoo.exceptions import AccessError, ValidationError
from odoo.service.model import call_kw
from odoo.tests.common import TransactionCase, new_test_user
from odoo.tools import mute_logger

from ..models import ingest, model_sharing
from ..record_code import TVBO, own_code


class TestModelSharing(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Dyn = cls.env['tvbo.dynamics']
        cls.Share = cls.env['tvbo.model_share']
        cls.alice = new_test_user(cls.env, login='tvbo_alice', groups='base.group_portal')
        cls.bob = new_test_user(cls.env, login='tvbo_bob', groups='base.group_portal')

    def _make_model(self, name, owner, state='draft'):
        """A user-saved model in publication ``state``, from which its visibility follows."""
        dyn = self.Dyn.create({'name': name})
        share = self.Share.create({
            'dynamics_id': dyn.id,
            'owner_user_id': owner.id,
            'publication_state': state,
        })
        return dyn, share

    def test_default_visibility_is_private(self):
        dyn = self.Dyn.create({'name': 'share_default'})
        share = self.Share.create({'dynamics_id': dyn.id, 'owner_user_id': self.alice.id})
        self.assertEqual(share.visibility, 'private')

    def test_one_share_per_model(self):
        dyn, _ = self._make_model('share_unique', self.alice)
        with self.assertRaises(psycopg2.IntegrityError), mute_logger('odoo.sql_db'):
            with self.env.cr.savepoint():
                self.Share.create({'dynamics_id': dyn.id, 'owner_user_id': self.bob.id})
                self.env.flush_all()

    def test_delete_model_cascades_share(self):
        dyn, share = self._make_model('share_cascade', self.alice)
        dyn.unlink()
        self.assertFalse(share.exists())

    def test_purge_removes_exclusive_children(self):
        rng = self.env['tvbo.range'].create({'lo': 0.0, 'hi': 1.0})
        param = self.env['tvbo.parameter'].create({'name': 'a', 'value': 1.0, 'domain': rng.id})
        channel = self.env['tvbo.coupling_input'].create({'name': 'c_glob'})
        dyn = self.Dyn.create({'name': 'share_purge', 'parameters': [(6, 0, param.ids)], 'coupling_inputs': [(6, 0, channel.ids)]})
        share = self.Share.create({'dynamics_id': dyn.id, 'owner_user_id': self.alice.id})
        self.Share.hold_saved_models()

        share.purge_model()

        self.assertFalse(dyn.exists(), 'model deleted')
        self.assertFalse(share.exists(), 'share cascaded')
        self.assertFalse(param.exists(), 'exclusive parameter removed')
        self.assertFalse(rng.exists(), 'nested range removed')
        self.assertFalse(channel.exists(), 'exclusive coupling input removed')

    def test_a_save_from_the_builder_keeps_the_coupling_inputs(self):
        channel = self.env['tvbo.coupling_input'].create({'name': 'c_glob'})
        dyn = self.Dyn.create({'name': 'share_resave', 'coupling_inputs': [(6, 0, channel.ids)]})
        model_sharing.delete_each(dyn._saved_model_children())
        self.assertEqual(dyn.coupling_inputs, channel)

    def test_an_experiment_is_run_for_validation_only_where_nothing_a_user_wrote_can_act(self):
        """The smoke-test runs what a user wrote: not with a tvbo that runs an equation that is Python, and never an experiment that names code of its own."""
        named = {'functions': {'f': {'source_code': 'data[::2]'}}}
        for refuses, spec, ran in ((False, {}, False), (True, named, False), (True, {}, True)):
            experiment = Mock(**{'model_dump.return_value': spec})
            with patch.object(model_sharing, 'refuses_code_in_records', return_value=refuses):
                self.assertEqual(self.Share._try_short_run(experiment)[0], ran)
            self.assertEqual(experiment.run.called, ran)

    def test_the_code_a_record_holds_and_the_outside_files_it_names_are_found(self):
        called = {'module': 'os', 'name': 'mkdir'}
        for held, place in (
            ({'network': {'graph_generator': {'builder': called}}}, 'network/graph_generator/builder/module'),
            ({'observations': {'o': {'class_reference': called}}}, 'observations/o/class_reference/module'),
            ({'functions': {'f': {'source_code': 'data[::2]'}}}, 'functions/f/source_code'),
            ({'edge_matrix_files': [{'path': '/etc/hosts'}]}, 'edge_matrix_files/0/path'),
            ({'parameters': {'q': {'source': '/etc/hosts'}}}, 'parameters/q/source'),
            ({'nodes': [{'subnetwork': {'bids_dir': '../../etc'}}]}, 'nodes/0/subnetwork/bids_dir'),
            ({'data_file': '~/connectome.h5'}, 'data_file'),
        ):
            self.assertEqual(own_code(held), place)
        curated = {'bids_dir': str(TVBO / 'database' / 'networks' / 'bids' / 'dk_average'), 'data_file': 'connectome.h5', 'parameters': {'q': {'source': 'tvbo:networks/dk_average'}}}
        self.assertIsNone(own_code(curated))

    @mute_logger('odoo.addons.base.models.ir_model')
    def test_a_portal_user_changes_no_share_on_their_own(self):
        """The controllers act for a portal user; through the ORM they could otherwise publish without review or claim another record."""
        model, share = self._make_model('own_draft', self.alice)
        other = self.Dyn.create({'name': 'unclaimed'})
        with self.assertRaises(AccessError):
            share.with_user(self.alice).write({'publication_state': 'published'})
        with self.assertRaises(AccessError):
            self.Share.with_user(self.alice).create({'dynamics_id': other.id})
        with self.assertRaises(AccessError):
            share.with_user(self.alice).unlink()

    def test_a_curated_record_cannot_be_saved_as_someones_own(self):
        curated = self.Dyn.create({'name': 'curated'})
        self.env['ir.model.data'].create({'module': ingest._INGEST_MODULE, 'name': 'models_curated_for_the_test', 'model': 'tvbo.dynamics', 'res_id': curated.id})
        with self.assertRaisesRegex(ValidationError, 'curated ground truth'):
            self.Share.create({'dynamics_id': curated.id, 'owner_user_id': self.alice.id})

    def test_the_seed_adopts_no_record_a_user_made(self):
        """A record a user made under the name of a curated one, saved or inside an experiment they saved, stays theirs."""
        self.Dyn.with_user(self.alice).sudo().create({'name': 'NamedLikeACuratedModel'})
        self.assertFalse(ingest._unmarked_row(self.env, self.Dyn.sudo(), {'name': 'NamedLikeACuratedModel'}))
        seeded = self.Dyn.create({'name': 'MadeBeforeTheMarkers'})
        self.assertEqual(ingest._unmarked_row(self.env, self.Dyn.sudo(), {'name': 'MadeBeforeTheMarkers'}), seeded)

    def test_what_a_check_quotes_from_a_submission_is_text_on_the_reviewers_page(self):
        _, share = self._make_model('quoted', self.alice)
        share.validation_report = json.dumps({'passed': False, 'checks': [{'id': 'schema', 'label': 'Schema', 'ok': False, 'detail': '<img src=x onerror=alert(1)>'}]})
        self.assertIn('&lt;img src=x onerror=alert(1)&gt;', share.validation_html)
        self.assertNotIn('<img', share.validation_html)

    def test_the_parts_of_a_model_saved_before_parts_were_recorded_are_recorded(self):
        parameter = self.env['tvbo.parameter'].create({'name': 'saved_before'})
        model, share = self._make_model('saved_before_parts', self.alice)
        model.parameters = parameter
        self.assertTrue(parameter.filtered_domain(self.Share.visibility_domain('tvbo.parameter', self.bob)))
        self.Share.hold_saved_models()
        self.assertFalse(parameter.filtered_domain(self.Share.visibility_domain('tvbo.parameter', self.bob)))
        self.assertIn(parameter.id, self.Share.saved_ids('tvbo.parameter'), 'a part is a saved record, not a curated one')
        self.Share.hold_saved_models()
        self.assertEqual(len(share.part_ids), 1, 'recorded once')

    def test_what_records_parts_or_tells_what_is_hidden_is_not_called_remotely(self):
        _, share = self._make_model('remote', self.alice)
        for method, args in (('hold', [share.ids, []]), ('purge_model', [share.ids]), ('visibility_domain', ['tvbo.dynamics']), ('saved_ids', ['tvbo.dynamics'])):
            with self.assertRaises(AccessError, msg=method):
                call_kw(self.Share.with_user(self.alice), method, args, {})
        with self.assertRaises(AccessError):
            share.with_user(self.alice).part_ids

    def test_record_rule_read_own_and_shared(self):
        _, a_priv = self._make_model('rr_a_priv', self.alice, 'draft')
        _, a_shared = self._make_model('rr_a_shared', self.alice, 'published')
        _, b_priv = self._make_model('rr_b_priv', self.bob, 'draft')
        _, b_shared = self._make_model('rr_b_shared', self.bob, 'published')

        visible = self.Share.with_user(self.alice).search([])
        self.assertIn(a_priv, visible, "own private visible")
        self.assertIn(a_shared, visible, "own shared visible")
        self.assertIn(b_shared, visible, "others' shared visible")
        self.assertNotIn(b_priv, visible, "others' private hidden")

    def test_record_rule_modify_own_only(self):
        """Staff may write shares, each only their own."""
        staff = new_test_user(self.env, login='tvbo_staff', groups='base.group_user')
        _, published = self._make_model('rr_write_shared', self.bob, 'published')
        _, own = self._make_model('rr_write_own', staff)
        own.with_user(staff).write({'review_decision_note': 'mine'})
        with self.assertRaises(AccessError):
            published.with_user(staff).write({'review_decision_note': 'not mine'})
