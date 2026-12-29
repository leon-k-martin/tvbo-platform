# -*- coding: utf-8 -*-
"""Backend tests for platform-only model ownership & sharing.

These run against the ORM (no live HTTP stack needed):

    odoo -u tvbo --test-enable --test-tags /tvbo --stop-after-init
"""
import json
from unittest.mock import patch

import psycopg2

from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.service.model import call_kw
from odoo.tests.common import TransactionCase, new_test_user
from odoo.tools import mute_logger

from ..models import ingest, model_sharing
from ..models import pydantic_loader
from tvbo_ui.guard import TVBO, own_code


class TestModelSharing(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Dyn = cls.env['tvbo.dynamics']
        cls.Share = cls.env['tvbo.model_share']
        cls.alice = new_test_user(cls.env, login='tvbo_alice', groups='base.group_portal')
        cls.bob = new_test_user(cls.env, login='tvbo_bob', groups='base.group_portal')
        cls.reviewer = new_test_user(cls.env, login='tvbo_reviewer', groups='base.group_user,tvbo.group_tvbo_reviewer')

    def _make_model(self, name, owner, state='draft'):
        """A user-saved model in publication ``state``, from which its visibility follows."""
        dyn = self.Dyn.create({'name': name})
        share = self.Share.create({
            'dynamics_id': dyn.id,
            'owner_user_id': owner.id,
            'publication_state': state,
        })
        return dyn, share

    def _made_by(self, user):
        """An environment whose records are made as a controller makes them for *user*."""
        return self.env(user=user.id, su=True)

    def _keep_by_seed(self, record):
        """Mark *record* as one the seed ingested from the ground truth."""
        self.env['ir.model.data'].create({'module': ingest._INGEST_MODULE, 'name': f'models_{record.name}', 'model': record._name, 'res_id': record.id})

    def _hidden_from(self, user, records):
        return not records.filtered_domain(self.Share.with_user(user).visibility_domain(records._name))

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

    def test_a_record_without_a_sharing_entry_that_nobody_curated_is_hidden(self):
        """What belongs to no saved element is curated only if the seed made it or an administrator added it to the library; anything else lost its sharing entry and was never published, whoever made it."""
        public = self.env.ref('base.public_user')
        left_behind = self._made_by(self.alice)['tvbo.dynamics'].create({'name': 'left_behind'})
        copied = self._made_by(self.reviewer)['tvbo.dynamics'].create({'name': 'copy_of_a_draft'})
        for user in (public, self.alice, self.reviewer):
            self.assertTrue(self._hidden_from(user, left_behind) and self._hidden_from(user, copied), user.login)
        self.Share.curate(copied)
        self.Share.curate(copied)
        for curated in (self.Dyn.create({'name': 'seeded'}), copied):
            self.assertFalse(self._hidden_from(public, curated), curated.name)

    def test_a_model_is_deleted_with_the_children_made_for_it(self):
        made = self._made_by(self.alice)
        rng = made['tvbo.range'].create({'lo': 0.0, 'hi': 1.0})
        param = made['tvbo.parameter'].create({'name': 'a', 'value': 1.0, 'domain': rng.id})
        channel = made['tvbo.coupling_input'].create({'name': 'c_glob'})
        dyn = made['tvbo.dynamics'].create({'name': 'deleted_with_children', 'parameters': [(6, 0, param.ids)], 'coupling_inputs': [(6, 0, channel.ids)]})
        share = self.Share.create({'dynamics_id': dyn.id, 'owner_user_id': self.alice.id})
        self.Share.repair()

        share.delete_elements()

        self.assertFalse(dyn.exists(), 'model deleted')
        self.assertFalse(share.exists(), 'share cascaded')
        self.assertFalse(param.exists(), 'exclusive parameter removed')
        self.assertFalse(rng.exists(), 'nested range removed')
        self.assertFalse(channel.exists(), 'exclusive coupling input removed')

    def test_the_coupling_inputs_are_not_counted_among_a_models_own_children(self):
        channel = self.env['tvbo.coupling_input'].create({'name': 'c_glob'})
        dyn = self.Dyn.create({'name': 'share_resave', 'coupling_inputs': [(6, 0, channel.ids)]})
        self.assertNotIn(channel, [record for records in dyn._saved_model_children() for record in records])

    def test_an_element_is_deleted_with_all_its_parts_or_not_at_all(self):
        parameter = self.env['tvbo.parameter'].create({'name': 'kept_with_its_model'})
        model, share = self._make_model('deleted_whole', self.alice)
        share.hold([parameter])
        with patch.object(type(parameter), 'unlink', side_effect=UserError('refused')), self.assertRaises(UserError):
            share.delete_elements()
        self.assertTrue(model.exists() and share.exists() and share.part_ids)

    def test_what_a_user_did_not_publish_goes_with_its_sharing_entry(self):
        """A draft never outlives its sharing entry or its owner."""
        carol = new_test_user(self.env, login='tvbo_carol', groups='base.group_portal')
        parameter = self.env['tvbo.parameter'].create({'name': 'of_a_draft'})
        draft, share = self._make_model('draft_of_carol', carol)
        stray = self._made_by(carol)['tvbo.dynamics'].create({'name': 'left_by_carol'})
        share.hold([parameter])
        published, kept = self._make_model('published_by_carol', carol, 'in_review')
        kept.with_env(self._made_by(carol))._log('submit')
        reviewer = new_test_user(self.env, login='tvbo_leaving_reviewer', groups='base.group_user,tvbo.group_tvbo_reviewer')
        kept.with_user(reviewer).action_approve()
        other, entry = self._make_model('entry_deleted', self.alice, 'in_review')
        entry.unlink()
        (carol | reviewer).unlink()
        self.assertFalse(draft.exists() or parameter.exists() or other.exists())
        self.assertTrue(self._hidden_from(self.bob, stray), 'what a deleted user left without a sharing entry stays hidden')
        self.assertEqual((kept.publication_state, kept.owner_user_id), ('published', self.env['res.users']), 'what was published outlives its owner')
        self.assertFalse(self._hidden_from(self.bob, published))

    def test_an_experiment_is_tried_for_validation(self):
        spec = {'id': 1, 'dynamics': {'name': 'm', 'state_variables': {'x': {'equation': {'rhs': '-x'}, 'initial_value': 1.0}}}, 'integration': {'method': 'Heun', 'step_size': 0.1, 'duration': 1e12}}
        with_code = {**spec, 'dynamics': {**spec['dynamics'], 'functions': {'f': {'name': 'f', 'source_code': 'data[::2]'}}}}
        checks = [self.Share._vcheck_runnable('experiment', pydantic_loader.validate(held, 'SimulationExperiment')) for held in (spec, with_code)]
        self.assertEqual([(check['ok'], check.get('skipped', False)) for check in checks], [(True, False), (True, True)])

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

    @mute_logger('odoo.addons.base.models.ir_model', 'odoo.addons.base.models.ir_rule')
    def test_no_user_changes_a_share_on_their_own(self):
        """The controllers act for portal users and staff; through the ORM they could otherwise publish without review or claim a record that is not theirs. A reviewer decides through the workflow alone, which asks for a note of its own when it sends an element back, and reads neither a draft nor the name of an element they may not see."""
        staff, reviewer = new_test_user(self.env, login='tvbo_staff', groups='base.group_user'), self.reviewer
        other = self.Dyn.create({'name': 'unclaimed'})
        for user in (self.alice, staff, reviewer):
            _, share = self._make_model('own_draft_of_' + user.login, user)
            with self.assertRaises(AccessError, msg=user.login):
                share.with_user(user).write({'publication_state': 'published'})
            with self.assertRaises(AccessError, msg=user.login):
                self.Share.with_user(user).create({'dynamics_id': other.id})
            with self.assertRaises(AccessError, msg=user.login):
                share.with_user(user).unlink()
        made_by_staff = self.Share.with_user(staff).sudo().create({'dynamics_id': other.id, 'owner_user_id': staff.id})
        self.assertFalse(made_by_staff.message_follower_ids, 'a maker on staff does not follow their own entry')
        model, submitted = self._make_model('submitted', self.bob, 'in_review')
        self.assertEqual((self._hidden_from(reviewer, model), self._hidden_from(staff, model)), (False, True), 'a reviewer sees what was submitted')
        as_reviewer = submitted.with_user(reviewer)
        self.assertEqual((as_reviewer.display_name, as_reviewer.button_open()['url']), (f'{model.display_name} — In review', f'/tvbo/kg/dynamics/{model.id}'))
        for vals in ({'publication_state': 'published'}, {'reviewer_id': self.alice.id}, {'validation_state': 'passed'}):
            with self.assertRaises(AccessError, msg=str(vals)):
                as_reviewer.write(vals)
        with self.assertRaises(AccessError, msg='the field would name the element'):
            as_reviewer.read(['dynamics_id'])
        submitted._notify_reviewers()
        as_reviewer.write({'review_decision_note': 'Looks right.'})
        as_reviewer.action_approve()
        self.assertEqual((submitted.publication_state, submitted.review_decision_note), ('published', False))
        with self.assertRaises(UserError, msg='the note of an earlier decision does not stand in for this one'):
            as_reviewer.action_reject()
        as_reviewer.write({'review_decision_note': 'Withdrawn: the equations do not match the paper.'})
        self.assertEqual(as_reviewer.button_reject()['res_model'], 'tvbo.model_share', 'the reviewer is taken back to the queue')
        self.assertEqual((submitted.publication_state, self._hidden_from(self.alice, model)), ('changes_requested', True))
        with self.assertRaises(AccessError, msg='what was sent back is its owner\'s again'):
            as_reviewer.read(['publication_state'])
        self.assertEqual(as_reviewer.sudo().display_name, '(private) — Changes requested', 'as chatter reads the name for this reviewer')
        self.assertFalse(self.env['mail.activity'].with_context(active_test=False).search([('res_model', '=', 'tvbo.model_share'), ('res_id', '=', submitted.id)]), 'no to-do keeps the name')
        self.assertFalse(submitted.message_follower_ids, 'nor is a reviewer mailed what is posted on the row')
        administrator = new_test_user(self.env, login='tvbo_administrator', groups='base.group_system')
        self.assertEqual(self.env['tvbo.publication_review'].with_user(administrator).search([('share_id', '=', submitted.id)]).mapped('action'), ['reject', 'approve'])
        _, draft = self._make_model('draft_of_bob', self.bob)
        self.assertFalse(self.Share.with_user(reviewer).search([('id', '=', draft.id)]), 'a draft is read by its owner alone')
        with self.assertRaises(AccessError):
            self.env['tvbo.publication_review'].with_user(reviewer).create({'share_id': submitted.id, 'action': 'approve'})
        _, sent_back = self._make_model('sent_back', self.bob, 'changes_requested')
        for vals in ({'publication_state': 'published'}, {'publication_state': 'in_review'}, {'visibility': 'shared'}, {'owner_user_id': reviewer.id}, {'dynamics_id': other.id}):
            with self.assertRaises(AccessError, msg=str(vals)):
                sent_back.with_user(reviewer).write(vals)

    def test_a_reviewer_does_not_approve_their_own_submission(self):
        administrator = new_test_user(self.env, login='tvbo_owner_administrator', groups='base.group_system')
        for owner in (self.reviewer, administrator):
            _, own = self._make_model('submitted_by_' + owner.login, owner, 'in_review')
            with self.assertRaises(UserError, msg=owner.login):
                own.with_user(owner).action_approve()
            self.assertEqual(own.publication_state, 'in_review')
            own._notify_reviewers()
            self.assertNotIn(owner, own.activity_ids.user_id, 'nor are they asked to')
        own.with_user(self.reviewer).action_approve()
        self.assertEqual((own.publication_state, own.reviewer_id), ('published', self.reviewer))

    def test_a_curated_record_cannot_be_saved_as_someones_own(self):
        curated = self.Dyn.create({'name': 'curated'})
        self._keep_by_seed(curated)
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

    def test_the_parts_of_an_element_saved_before_parts_were_recorded_are_recorded(self):
        """What the maker of an element made with it is its part; a record of someone else that it links is not, nor one its maker made at another time, and an element the seed made gets none."""
        made = self._made_by(self.alice)
        parameter = made['tvbo.parameter'].create({'name': 'saved_before'})
        linked = self.env['tvbo.parameter'].create({'name': 'made_by_someone_else'})
        later = made['tvbo.dynamics'].create({'name': 'made_at_another_time'})
        self.env.flush_all()
        self.env.cr.execute("UPDATE tvbo_dynamics SET create_date = create_date + interval '1 hour' WHERE id = %s", [later.id])
        later.invalidate_recordset(['create_date'])
        model = made['tvbo.dynamics'].create({'name': 'saved_before_parts', 'parameters': [(6, 0, (parameter | linked).ids)], 'derived_from_model': later.id})
        share = self.Share.create({'dynamics_id': model.id, 'owner_user_id': self.alice.id})
        seeded, _ = self._make_model('made_by_the_seed', self.alice)
        seeded.parameters = self.env['tvbo.parameter'].create({'name': 'of_a_seeded_model'})
        self.assertTrue(self._hidden_from(self.alice, parameter), 'no sharing entry until it is recorded')
        self.Share.repair()
        self.assertEqual((self._hidden_from(self.alice, parameter), self._hidden_from(self.bob, parameter)), (False, True))
        self.assertFalse(self._hidden_from(self.bob, linked) or self._hidden_from(self.bob, seeded.parameters))
        self.assertIn(parameter.id, self.Share.saved_ids('tvbo.parameter'), 'a part is a saved record, not a curated one')
        missed = made['tvbo.state_variable'].create({'name': 'missed_by_an_earlier_run'})
        model.with_env(made).state_variables = missed
        self.Share.repair()
        self.assertEqual(share.part_ids.mapped(lambda part: (part.res_model, part.res_id)), [('tvbo.parameter', parameter.id), ('tvbo.state_variable', missed.id)], 'each recorded once')

    def test_a_child_is_recorded_only_for_the_owner_who_made_it(self):
        """A model's child is its part when its owner made it, whoever made the model; one whose maker is gone or that an administrator added to the library is not."""
        pushed = self._made_by(self.env.ref('base.public_user'))['tvbo.dynamics'].create({'name': 'pushed_before_keys_acted'})
        saved_later = self._made_by(self.alice)['tvbo.parameter'].create({'name': 'saved_later_by_the_owner'})
        pushed.parameters = saved_later
        self.Share.create({'dynamics_id': pushed.id, 'owner_user_id': self.alice.id})
        claimed, _ = self._make_model('made_by_the_seed_and_saved_over', self.alice)
        saved_over = self._made_by(self.alice)['tvbo.parameter'].create({'name': 'saved_over_a_seeded_model'})
        claimed.parameters = saved_over
        published, _ = self._make_model('published_without_owner', self.env['res.users'], 'published')
        added = self._made_by(self.reviewer)['tvbo.parameter'].create({'name': 'added_by_a_reviewer'})
        published.parameters = added
        library = self._made_by(self.reviewer)['tvbo.parameter'].create({'name': 'in_the_library'})
        self.Share.curate(library)
        own = self._made_by(self.reviewer)['tvbo.dynamics'].create({'name': 'draft_of_a_reviewer', 'parameters': [(6, 0, library.ids)]})
        self.Share.create({'dynamics_id': own.id, 'owner_user_id': self.reviewer.id})
        self.env.flush_all()
        self.env.cr.execute('UPDATE tvbo_dynamics SET create_uid = NULL WHERE id = %s', [published.id])
        self.env.cr.execute('UPDATE tvbo_parameter SET create_uid = NULL WHERE id = %s', [added.id])
        self.env.invalidate_all()
        self.Share.repair()
        for part in (saved_later, saved_over):
            self.assertEqual((self._hidden_from(self.alice, part), self._hidden_from(self.bob, part)), (False, True), part.name)
        self.assertTrue(self._hidden_from(self.bob, added), 'two deleted makers are not the same maker')
        self.assertFalse(self._hidden_from(self.bob, library))

    def test_a_model_without_a_sharing_entry_becomes_the_draft_of_its_maker(self):
        """What a user made and that lost its sharing entry is theirs again, as a draft; what nobody can be named for stays hidden."""
        parameter = self._made_by(self.alice)['tvbo.parameter'].create({'name': 'of_a_lost_model'})
        lost = self._made_by(self.alice)['tvbo.dynamics'].create({'name': 'lost_its_entry', 'parameters': [(6, 0, parameter.ids)]})
        pushed = self._made_by(self.alice)['tvbo.simulation_experiment'].create({'label': 'lost_its_entry_too', 'record_id': 990010, 'dynamics': lost.id})
        base = self._made_by(self.alice)['tvbo.dynamics'].create({'name': 'base_of_a_lost_model'})
        derived = self._made_by(self.alice)['tvbo.dynamics'].create({'name': 'lost_with_its_base', 'derived_from_model': base.id})
        anonymous = self._made_by(self.env.ref('base.public_user'))['tvbo.dynamics'].create({'name': 'pushed_by_nobody'})
        taken_over = self._made_by(self.alice)['tvbo.dynamics'].create({'name': 'kept_by_the_seed'})
        self._keep_by_seed(taken_over)
        with patch.object(type(self.Share), '_made_with', side_effect=UserError('unreadable')), mute_logger('odoo.addons.tvbo.models.model_sharing'):
            self.Share.repair()
        self.assertFalse(self.Share.search([('experiment_id', '=', pushed.id)]), 'a repair that fails adopts nothing and lets the seed go on')
        self.Share.repair()
        adopted = self.Share.search(['|', ('experiment_id', '=', pushed.id), ('dynamics_id', '=', derived.id)])
        self.assertEqual((len(adopted), adopted.owner_user_id, set(adopted.mapped('publication_state'))), (2, self.alice, {'draft'}))
        for record in (pushed, lost, parameter, derived, base):
            self.assertEqual((self._hidden_from(self.alice, record), self._hidden_from(self.bob, record)), (False, True), record.display_name)
        self.assertFalse(self.Share.search([('dynamics_id', 'in', (lost + base + anonymous + taken_over).ids)]), 'a part, a record of nobody and one the seed keeps get no entry of their own')
        self.assertTrue(self._hidden_from(self.alice, anonymous))

    def test_what_records_parts_or_tells_what_is_hidden_is_not_called_remotely(self):
        _, share = self._make_model('remote', self.alice)
        for method, args in (('hold', [share.ids, []]), ('delete_elements', [share.ids]), ('repair', []), ('run_technical_validation', [share.ids]), ('held', [share.ids]), ('visibility_domain', ['tvbo.dynamics']), ('visible_shares_domain', []), ('hidden_ids', []), ('saved_ids', ['tvbo.dynamics']), ('curate', [share.dynamics_id.ids])):
            with self.assertRaises(AccessError, msg=method):
                call_kw(self.Share.with_user(self.alice), method, args, {})
        with self.assertRaises(AccessError):
            share.with_user(self.alice).part_ids

    def test_record_rule_read_own_and_shared(self):
        _, a_priv = self._make_model('rr_a_priv', self.alice, 'draft')
        _, a_shared = self._make_model('rr_a_shared', self.alice, 'published')
        _, b_priv = self._make_model('rr_b_priv', self.bob, 'draft')
        _, b_shared = self._make_model('rr_b_shared', self.bob, 'published')

        _, b_with_a = self._make_model('rr_b_with_a', self.bob, 'draft')
        b_with_a.shared_user_ids = self.alice

        self.assertEqual(self.Share.with_user(self.alice).search([('id', 'in', (a_priv | a_shared | b_priv | b_shared | b_with_a).ids)]), a_priv | a_shared | b_with_a, 'a row is read by its owner and by those it is shared with; who else sees the element is decided in the controllers')
