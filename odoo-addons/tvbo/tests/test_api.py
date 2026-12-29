# -*- coding: utf-8 -*-
"""HTTP tests for the authenticated REST API (controllers/api.py).

These exercise the *controller* access logic — which deliberately runs as
``auth='public'`` + manual owner/visibility filters (the schema entities carry
no ownership fields), so it is NOT covered by the ORM record-rule tests. Run:

    odoo -u tvbo --test-enable --test-tags /tvbo --stop-after-init
"""
import json
import os
import tempfile
from unittest.mock import patch

from markupsafe import escape

from odoo.tests import tagged
from odoo.tests.common import HttpCase, new_test_user


@tagged('post_install', '-at_install')
class TestApiHttp(HttpCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Dyn = cls.env['tvbo.dynamics']
        cls.Exp = cls.env['tvbo.simulation_experiment']
        cls.Share = cls.env['tvbo.model_share']
        cls.alice = new_test_user(cls.env, login='api_alice', groups='base.group_portal')
        cls.bob = new_test_user(cls.env, login='api_bob', groups='base.group_portal')
        _, cls.key = cls.env['tvbo.api_key'].generate('test', cls.alice)
        cls.auth = {'Authorization': 'Bearer ' + cls.key}
        cls._seq = 0  # source of unique record_id values for created experiments

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #
    def _share(self, field, target, owner, state):
        """Give ``target`` an owner and a publication state, from which its visibility follows."""
        self.Share.create({field: target.id, 'owner_user_id': owner.id, 'publication_state': state})

    def _model(self, name, owner=None, state='draft'):
        dyn = self.Dyn.create({'name': name})
        if owner is not None:
            self._share('dynamics_id', dyn, owner, state)
        return dyn

    def _exp(self, label, owner=None, state='draft'):
        # tvbo.simulation_experiment requires an integer record_id; use high,
        # unique values to avoid clashing with seeded experiments.
        type(self)._seq += 1
        exp = self.Exp.create({'label': label, 'record_id': 900000 + type(self)._seq})
        if owner is not None:
            self._share('experiment_id', exp, owner, state)
        return exp

    # Detail/push endpoints lazily cold-load the LinkML schema on first use,
    # which can take well over the default 10s url_open timeout in a fresh
    # container; allow plenty of headroom.
    _TIMEOUT = 120

    def _get(self, path, headers=None):
        self.env.flush_all()
        return self.url_open(
            path, headers=self.auth if headers is None else headers, timeout=self._TIMEOUT)

    def _post(self, path, body, ctype='application/x-yaml', headers=None):
        self.env.flush_all()
        h = dict(self.auth if headers is None else headers)
        h['Content-Type'] = ctype
        data = body if isinstance(body, bytes) else body.encode('utf-8')
        return self.url_open(path, data=data, headers=h, timeout=self._TIMEOUT)

    # ------------------------------------------------------------------ #
    # Auth
    # ------------------------------------------------------------------ #
    def test_auth_required(self):
        self.assertEqual(self._get('/api/tvbo/v1/models', headers={}).status_code, 401)
        self.assertEqual(
            self._get('/api/tvbo/v1/models', headers={'Authorization': 'Bearer tvbo_bogus'}).status_code,
            401)
        self.assertEqual(self._get('/api/tvbo/v1/models').status_code, 200)

    # ------------------------------------------------------------------ #
    # Models
    # ------------------------------------------------------------------ #
    def test_models_list_scoping(self):
        a_priv = self._model('api_a_priv', self.alice, 'draft')
        a_shared = self._model('api_a_shared', self.alice, 'published')
        b_priv = self._model('api_b_priv', self.bob, 'draft')
        b_shared = self._model('api_b_shared', self.bob, 'published')
        ids = {m['id'] for m in self._get('/api/tvbo/v1/models').json()['data']}
        self.assertIn(a_priv.id, ids, 'own private listed')
        self.assertIn(a_shared.id, ids, 'own shared listed')
        self.assertIn(b_shared.id, ids, "others' shared listed")
        self.assertNotIn(b_priv.id, ids, "others' private hidden")

    def test_model_detail_access(self):
        own = self._model('api_detail_own', self.alice, 'draft')
        shared = self._model('api_detail_shared', self.bob, 'published')
        hidden = self._model('api_detail_hidden', self.bob, 'draft')
        public = self._model('api_detail_public')  # no share -> ground-truth/public
        self.assertEqual(self._get('/api/tvbo/v1/models/%d' % own.id).status_code, 200)
        self.assertEqual(self._get('/api/tvbo/v1/models/%d' % shared.id).status_code, 200)
        self.assertEqual(self._get('/api/tvbo/v1/models/%d' % hidden.id).status_code, 404,
                         "others' private -> 404")
        self.assertEqual(self._get('/api/tvbo/v1/models/%d' % public.id).status_code, 200)
        self.assertEqual(self._get('/api/tvbo/v1/models/99999999').status_code, 404,
                         'missing -> 404 (not 422)')

    def test_model_push_creates_and_replaces(self):
        r1 = self._post('/api/tvbo/v1/models', 'name: ApiPush\nlabel: One\ndescription: d\n')
        self.assertEqual(r1.status_code, 201)
        self.assertEqual(r1.json()['visibility'], 'private')
        mine = [m for m in self._get('/api/tvbo/v1/models').json()['data'] if m['name'] == 'ApiPush']
        self.assertEqual(len(mine), 1)
        self.assertTrue(mine[0]['mine'])
        # Re-push under the same name -> replace in place, not duplicate.
        r2 = self._post('/api/tvbo/v1/models', 'name: ApiPush\nlabel: Two\ndescription: d\n')
        self.assertEqual(r2.status_code, 201)
        self.assertEqual(r2.json()['id'], r1.json()['id'], 'it keeps its address')
        again = [m for m in self._get('/api/tvbo/v1/models').json()['data'] if m['name'] == 'ApiPush']
        self.assertEqual(len(again), 1, 'replace-on-name: still exactly one')
        self.assertEqual(again[0]['label'], 'Two', 'updated in place')

    def test_a_push_replaces_what_was_reviewed_only_by_its_id_which_also_renames(self):
        first = self._post('/api/tvbo/v1/models', 'name: ApiReviewed\nlabel: One\n').json()
        share = self.Share.search([('dynamics_id', '=', first['id'])])
        for state in ('in_review', 'published'):
            share.publication_state = state
            refused = self._post('/api/tvbo/v1/models', 'name: ApiReviewed\nlabel: Two\n')
            self.assertEqual((refused.status_code, refused.json()['error'], refused.json()['id']), (409, 'name_taken', first['id']))
            share.invalidate_recordset()
            self.assertEqual((share.publication_state, share.dynamics_id.label), (state, 'One'))
        renamed = self._post(f"/api/tvbo/v1/models?replace={first['id']}", 'name: ApiRenamed\nlabel: Two\n').json()
        share.invalidate_recordset()
        self.assertEqual((renamed['id'], renamed['name'], share.publication_state), (first['id'], 'ApiRenamed', 'draft'))
        self.assertFalse(self.Dyn.search([('name', '=', 'ApiReviewed')]))
        of_bob = self._model('ApiOfBob', self.bob)
        for replace in (of_bob.id, 'abc'):
            refused = self._post(f'/api/tvbo/v1/models?replace={replace}', 'name: ApiTakenOver\n')
            self.assertEqual((refused.status_code, refused.json()['detail']), (422, 'replace names no element of yours.'))
        self.assertFalse(self.Dyn.search([('name', '=', 'ApiTakenOver')]))

    def test_an_equation_that_is_code_never_runs_when_a_model_is_written_as_code(self):
        """A pushed model whose equation is Python and not mathematics must not run on the server: tvbo refuses it."""
        mark = os.path.join(self.enterContext(tempfile.TemporaryDirectory()), 'mark')
        for equation, status in (('-V', 200), (f"V + 0*len(str(open('{mark}', 'w')))", 422)):
            pushed = self._post('/api/tvbo/v1/models', json.dumps({'spec': {'name': 'ApiCode', 'state_variables': {'V': {'equation': {'lhs': 'V', 'rhs': equation}}}}}), ctype='application/json')
            self.assertEqual(pushed.status_code, 201)
            self.authenticate('api_alice', 'api_alice')
            self.assertEqual(self._get(f"/tvbo/kg/dynamics/{pushed.json()['id']}/yaml", headers={}).status_code, 200)
            self.assertEqual(self._get(f"/tvbo/kg/dynamics/{pushed.json()['id']}/code/numpy", headers={}).status_code, status)
        self.assertFalse(os.path.exists(mark))

    def test_the_code_and_the_files_a_pushed_experiment_names_stay_untouched_for_its_bundle(self):
        """tvbo settles the network for a bundle: it imports and calls the `builder` a network names, here one that would make a folder, and reads the files it names."""
        made = os.path.join(self.enterContext(tempfile.TemporaryDirectory()), 'made')
        generator = {'name': 'g', 'type': 'x', 'parameters': {'path': {'value': made}}, 'builder': {'module': 'os', 'name': 'mkdir'}}
        named = {'ApiBuilder': {'graph_generator': generator}, 'ApiFile': {'edge_matrix_files': [{'path': '/etc/hosts'}]}, 'ApiSource': {'parameters': {'q': {'source': '/etc/hosts', 'measure': 'm'}}}}
        for label, network in named.items():
            pushed = self._post('/api/tvbo/v1/experiments', json.dumps({'label': label, 'network': network}), ctype='application/json')
            self.assertEqual(pushed.status_code, 201)
            self.authenticate('api_alice', 'api_alice')
            bundle = self._get(f"/tvbo/kg/experiment/{pushed.json()['id']}/bundle", headers={})
            self.assertEqual(bundle.status_code, 422)
            self.assertIn('holds code or names a file of its own', bundle.json()['errors'])
        self.assertFalse(os.path.exists(made))

    def test_a_network_too_large_for_the_server_is_refused_wherever_it_is_named(self):
        """tvbo builds a network inside a node too, and a node template once per node; a name that looks like a number is no size, and a size that is not finite is too large."""
        from tvbo_ui.guard import MAX_NODES, _nodes

        inner = {'number_of_nodes': 50, 'graph_generator': {'type': 'ErdosRenyi', 'parameters': {'p': {'value': 0.1}}}}
        large = [{'number_of_nodes': MAX_NODES + 1}, {'nodes': [{'id': 0, 'subnetwork': {'number_of_nodes': MAX_NODES + 1}}]}, {'number_of_nodes': 100, 'node_template': {'subnetwork': inner}}, {'graph_generator': {'parameters': {'sizes': {'value': [MAX_NODES, 1]}}}}, {'graph_generator': {'parameters': {'n': {'value': 'nan'}}}}]
        small = [{}, inner, {'nodes': [{'id': 0, 'subnetwork': inner}]}, {'number_of_nodes': 3, 'graph_generator': {'name': '30000', 'parameters': {'seed': {'value': 99999}}}}]
        self.assertTrue(all(_nodes(network) > MAX_NODES for network in large))
        self.assertTrue(all(_nodes(network) <= MAX_NODES for network in small))

    def test_an_experiment_keeps_the_node_count_its_generator_needs(self):
        self.authenticate('api_alice', 'api_alice')
        saved = self._save(cls='SimulationExperiment', label='ApiGenerated', network={'number_of_nodes': 12, 'graph_generator': {'name': 'g', 'type': 'ErdosRenyi'}}).json()
        self.assertEqual(self._get(f"/tvbo/kg/experiment/{saved['id']}/json", headers={}).json()['network']['number_of_nodes'], 12)

    def _save(self, visibility='private', cls='Dynamics', known=None, **spec):
        """What the Experiment Builder's save answers for *spec*, as the signed-in user, where *known* is the id of the element it was opened from or saved as."""
        return self._post('/tvbo/ui/push', json.dumps({'spec': spec, 'visibility': visibility, 'cls': cls, 'known': known}), ctype='application/json', headers={})

    def test_a_save_from_the_builder_makes_a_private_draft_or_nothing(self):
        self.authenticate('api_alice', 'api_alice')
        model = {'parameters': {'builder_only_a': {'value': 1.0, 'domain': {'lo': 0, 'hi': 2}}, 'builder_unset': {'unit': 'ms'}}, 'state_variables': {'x': {'equation': {'lhs': 'Derivative(x, t)', 'rhs': '-a*x'}}}}
        saved = self._save(name='BuilderSaved', **model).json()
        share = self.Share.search([('dynamics_id', '=', saved['id'])])
        self.assertEqual((share.owner_user_id, share.publication_state, saved['url']), (self.alice, 'draft', f"/tvbo/kg/dynamics/{saved['id']}"))
        stored = share.dynamics_id
        self.assertEqual((stored.parameters[0].domain.hi, stored.state_variables.equation.rhs), (2, '-a*x'))
        self.assertTrue(share.part_ids, 'the records made for the model are its parts')
        with patch.object(type(self.Share), 'hold', side_effect=ValueError('no part could be recorded')):
            self.assertEqual(self._save(name='BuilderFailed', **model).status_code, 400)
            self.assertEqual(self._save(name='BuilderSaved', known=saved['id'], description='half saved').status_code, 400)
        self.assertFalse(self.Dyn.search([('name', '=', 'BuilderFailed')]), 'a failed save leaves no model without an owner')
        self.assertEqual(self.env['tvbo.parameter'].search_count([('name', '=', 'builder_only_a')]), 1, 'nor the parts made for it')
        stored.invalidate_recordset()
        self.assertFalse(stored.description, 'and leaves what was stored as it was')

    def test_saving_again_updates_the_element_in_place(self):
        """Its address, its collaborators and its history stay, what it held before goes, what it only linked stays, and a number nobody gave stays not given."""
        self.authenticate('api_alice', 'api_alice')
        saved = self._save(name='BuilderAgain', description='first', number_of_modes=3, parameters={'again_a': {'value': 1.0}}).json()
        share = self.Share.search([('dynamics_id', '=', saved['id'])])
        share.share_with_users(self.bob)
        from_the_library = self.env['tvbo.function'].create({'name': 'linked_from_the_library'})
        share.dynamics_id.functions += from_the_library
        self.assertEqual(self._save(name='BuilderAgain', known=saved['id'], parameters={'again_b': {'unit': 'ms'}}).json()['id'], saved['id'])
        stored = self.Dyn.browse(saved['id'])
        self.env.invalidate_all()
        self.assertEqual((stored.parameters.mapped('name'), stored.description, share.exists().shared_user_ids), (['again_b'], False, self.bob))
        self.assertFalse(self.env['tvbo.parameter'].search([('name', '=', 'again_a')]), 'the replaced part is gone')
        self.assertEqual(share.part_ids.mapped('res_id'), stored.parameters.ids, 'and the new one is recorded')
        self.assertTrue(from_the_library.exists())
        read = self._get(f"/tvbo/kg/dynamics/{saved['id']}/json", headers={}).json()
        self.assertNotIn('value', read['parameters']['again_b'])
        self.assertEqual(self.Dyn.search_count([('name', '=', 'BuilderAgain')]), 1)

    def test_an_experiment_is_saved_from_the_builder_and_submitted(self):
        self.authenticate('api_alice', 'api_alice')
        saved = self._save('shared', 'SimulationExperiment', id=1, label='BuilderExperiment', dynamics={'name': 'BuilderInner'}).json()
        share = self.Share.search([('experiment_id', '=', saved['id'])])
        self.assertEqual((share.owner_user_id, share.experiment_id.label), (self.alice, 'BuilderExperiment'))
        self.assertTrue(saved['message'], 'it says what became of the submission')
        self.assertIn('BuilderExperiment', self._get('/my/models', headers={}).text)
        self.assertEqual(self._get(saved['url'], headers={}).status_code, 200)

    def test_nobody_saves_without_an_account(self):
        refused = self._save(name='BuilderAnonymous')
        self.assertEqual((refused.status_code, refused.json()['detail']), (400, 'Log in to save to your account.'))
        self.assertFalse(self.Dyn.search([('name', '=', 'BuilderAnonymous')]))
        self.authenticate('api_alice', 'api_alice')
        body = json.dumps({'spec': {'name': 'BuilderFromAnotherSite'}, 'visibility': 'private', 'cls': 'Dynamics'})
        for ctype in ('text/plain', 'application/x-www-form-urlencoded', 'multipart/form-data; boundary=x'):
            self.assertEqual(self._post('/tvbo/ui/push', body, ctype=ctype, headers={}).status_code, 400, 'a form of another site cannot send it')
        self.assertFalse(self.Dyn.search([('name', '=', 'BuilderFromAnotherSite')]))

    def test_a_save_replaces_another_element_of_the_same_name_only_when_told_to(self):
        self.authenticate('api_alice', 'api_alice')
        first = self._save(name='BuilderTaken', description='the first').json()
        answer = self._save(name='BuilderTaken', description='the second').json()
        self.assertEqual(answer, {'taken': {'id': first['id'], 'url': first['url'], 'published': False}})
        stored = self.Dyn.browse(first['id'])
        self.assertEqual((self.Dyn.search_count([('name', '=', 'BuilderTaken')]), stored.description), (1, 'the first'))
        self.assertEqual(self._save(name='BuilderTaken', known=first['id'], description='the second').json()['id'], first['id'])
        stored.invalidate_recordset()
        self.assertEqual(stored.description, 'the second')

    def test_a_save_under_a_new_name_renames_the_element_it_was_opened_from(self):
        self.authenticate('api_alice', 'api_alice')
        first, other = (self._save(name=name).json() for name in ('BuilderOld', 'BuilderOther'))
        self.assertEqual(self._save(name='BuilderOther', known=first['id']).json()['taken']['id'], other['id'], 'another one has that name')
        self.assertEqual(self._save(name='BuilderNew', known=first['id']).json()['id'], first['id'])
        self.env.invalidate_all()
        self.assertEqual((self.Dyn.browse(first['id']).name, self.Dyn.search_count([('name', '=', 'BuilderOld')])), ('BuilderNew', 0))
        self.assertNotEqual(self._save(name='BuilderCopy').json()['id'], first['id'], 'and without it a new one is made')
        of_bob = self._model('BuilderOfBob', self.bob)
        self.assertNotEqual(self._save(name='BuilderMine', known=of_bob.id).json()['id'], of_bob.id, 'nor is another user\'s replaced')
        self.assertEqual(of_bob.name, 'BuilderOfBob')
        own = {'Dynamics': {'id': first['id'], 'url': first['url'], 'name': 'BuilderNew', 'published': False}}
        for opened, known in ((first['id'], own), (of_bob.id, {}), ('x', {}), (f"{first['id']}&experiment=1", {})):
            page = self._get(f'/tvbo/configurator?dynamics={opened}', headers={}).text
            self.assertIn(f'data-known="{escape(json.dumps(known))}"', page)

    def test_a_zero_and_a_no_come_back_as_they_were_saved(self):
        """Odoo stores a JSON zero as nothing and reads nothing as ``False``; a value nobody gave stays not given."""
        self.authenticate('api_alice', 'api_alice')
        spec = {'autonomous': False, 'parameters': {'a': {'value': 0, 'domain': {'lo': 0, 'hi': 2}}, 'b': {'unit': 'ms'}}, 'state_variables': {'x': {'initial_value': 0, 'equation': {'rhs': '-a*x'}}}}
        saved = self._save(name='BuilderZeros', **spec).json()
        for _again in range(2):
            read = self._get(f"/tvbo/kg/dynamics/{saved['id']}/json", headers={}).json()
            self.assertEqual((read['autonomous'], read['parameters']['a']['value'], read['parameters']['a']['domain']['lo'], read['state_variables']['x']['initial_value']), (False, 0, 0, 0))
            self.assertNotIn('value', read['parameters']['b'])
            self.assertEqual(self._save(known=saved['id'], **read).json()['id'], saved['id'])

    def test_a_record_tvbo_cannot_write_says_why(self):
        self.authenticate('api_alice', 'api_alice')
        for i, rhs in enumerate(('-x +* 2', 'sin(x')):
            saved = self._save(name=f'BuilderBroken{i}', state_variables={'x': {'equation': {'rhs': rhs}}}).json()
            report = self._get(f"/tvbo/kg/dynamics/{saved['id']}/report", headers={})
            self.assertEqual(report.status_code, 422)
            self.assertTrue(report.json()['errors'])
        huge = self._save(cls='SimulationExperiment', id=1, label='BuilderHuge', dynamics={'name': 'HugeModel'}, network={'number_of_nodes': 10**9}).json()
        self.assertIn('more than 2000 nodes', self._get(f"/tvbo/kg/experiment/{huge['id']}/bundle", headers={}).json()['errors'])

    def test_saving_over_a_reviewed_model_takes_it_back_to_draft(self):
        """What reviewers approved or are looking at is no longer what is stored; a model sent back with a note keeps the note."""
        self.authenticate('api_alice', 'api_alice')
        first = self._save(name='BuilderReviewed', description='as submitted').json()
        share = self.Share.search([('dynamics_id', '=', first['id'])])
        for state, after in (('published', 'draft'), ('in_review', 'draft'), ('changes_requested', 'changes_requested')):
            share.publication_state = state
            self._save(name='BuilderReviewed', known=first['id'], description=f'changed while {state}')
            share.invalidate_recordset()
            self.assertEqual((share.dynamics_id.id, share.publication_state), (first['id'], after))

    def test_the_page_of_a_saved_model_has_its_report_and_its_owners_actions(self):
        """The report is written from the model itself: a saved model that carries a curated one's name never shows the curated report."""
        self.authenticate('api_alice', 'api_alice')
        saved = self._save(name='JansenRit', state_variables={'q': {'equation': {'lhs': 'Derivative(q, t)', 'rhs': '-q'}}}).json()
        self.assertEqual(self.url_open(f"/tvbo/model/{saved['id']}", allow_redirects=False).headers['Location'].split('8069')[-1].rsplit('/tvbo')[-1], f"/kg/dynamics/{saved['id']}")
        page = self._get(saved['url'], headers={}).text
        self.assertIn('Saved by', page)
        self.assertIn('Share or publish', page)
        report = self._get(saved['url'] + '/report', headers={})
        self.assertEqual(report.status_code, 200)
        self.assertIn(saved['url'] + '/report', page)
        self.assertIn('\\dot{q}', report.text)
        self.Share.search([('dynamics_id', '=', saved['id'])]).publication_state = 'published'
        self.authenticate(None, None)
        self.assertNotIn('Share or publish', self._get(saved['url'], headers={}).text)

    def test_a_report_runs_nothing_a_record_names(self):
        self.authenticate('api_alice', 'api_alice')
        mark = os.path.join(self.enterContext(tempfile.TemporaryDirectory()), 'mark')
        named = {'functions': {'f': {'source_code': f"open('{mark}', 'w')"}}}, {'state_variables': {'V': {'equation': {'lhs': 'V', 'rhs': f"V + 0*len(str(open('{mark}', 'w')))"}}}}
        for i, spec in enumerate(named):
            saved = self._save(name=f'ApiReport{i}', **spec).json()
            self.assertIn(self._get(saved['url'] + '/report', headers={}).status_code, (404, 422))
        self.assertFalse(os.path.exists(mark))

    def _visible(self, records, user):
        """Whether *user* may see any of *records*."""
        return bool(records.filtered_domain(self.Share.with_user(user).visibility_domain(records._name)))

    def test_what_an_experiment_holds_is_seen_where_the_experiment_is(self):
        """A pushed experiment brings its own model, network and integrator, which have no owner record of their own."""
        nested = {'label': 'ApiHolder', 'dynamics': {'name': 'ApiNestedModel'}, 'network': {'label': 'ApiNestedNetwork', 'number_of_nodes': 2}, 'integration': {'method': 'ApiNestedMethod'}}
        staff = new_test_user(self.env, login='api_staff', groups='base.group_user')
        public = self.env.ref('base.public_user')
        for owner in (self.alice, staff):
            _, key = self.env['tvbo.api_key'].generate('holder', owner)
            pushed = self._post('/api/tvbo/v1/experiments', json.dumps(nested), ctype='application/json', headers={'Authorization': 'Bearer ' + key})
            self.assertEqual(pushed.status_code, 201, pushed.text)
            share = self.Share.search([('experiment_id', '=', pushed.json()['id'])])
            model, network, integrator = share.experiment_id.dynamics, share.experiment_id.network, share.experiment_id.integration
            for part in (model, network, integrator):
                self.assertEqual((self._visible(part, owner), self._visible(part, self.bob), self._visible(part, public)), (True, False, False), part)
            listed = self._get('/tvbo/api/kg/data', headers={}).text
            self.assertFalse('ApiNestedModel' in listed or 'ApiNestedMethod' in listed)
            self.assertEqual(self._get(f'/tvbo/kg/dynamics/{model.id}', headers={}).status_code, 404)
            share.share_with_users(self.bob)
            self.assertEqual((self._visible(model, self.bob), self._visible(model, public)), (True, False), 'shared with one person')
            share.unshare_user(self.bob)
            self.assertFalse(self._visible(model, self.bob))
            share.publication_state = 'published'
            self.assertTrue(self._visible(model, self.bob) and self._visible(network, public))
            self.assertEqual(self._get(f'/tvbo/kg/dynamics/{model.id}', headers={}).status_code, 200)
            share.withdraw()
            self.assertFalse(self._visible(model, self.bob) or self._visible(network, public), 'withdrawn')
            share.delete_elements()
            self.assertFalse(model.exists() or network.exists() or integrator.exists(), 'the parts go with the element')

    def test_a_name_in_a_pushed_record_links_no_draft_of_another_user(self):
        secret = self._model('ApiSecretOfBob', self.bob, 'draft')
        pushed = self._post('/api/tvbo/v1/models', json.dumps({'name': 'ApiDerived', 'derived_from_model': 'ApiSecretOfBob'}), ctype='application/json')
        self.assertEqual(pushed.status_code, 201, pushed.text)
        linked = self.Dyn.browse(pushed.json()['id']).derived_from_model
        self.assertEqual((linked.name, linked.create_uid), ('ApiSecretOfBob', self.alice), 'a record of that name made for the pushed one')
        self.assertNotEqual(linked, secret)
        self.assertFalse(self._visible(linked, self.bob))

    def _push_derived(self, name, base):
        """The model *name* as alice pushes it, derived from the model named *base*."""
        pushed = self._post('/api/tvbo/v1/models', json.dumps({'name': name, 'derived_from_model': base}), ctype='application/json')
        self.assertEqual(pushed.status_code, 201, pushed.text)
        return self.Dyn.browse(pushed.json()['id'])

    def test_a_part_belongs_to_one_element(self):
        first = self._push_derived('ApiFirst', 'ApiBase')
        base = first.derived_from_model
        other = self._push_derived('ApiOther', 'ApiBase')
        self.assertNotEqual(other.derived_from_model, base, 'a name links no part of another element')
        again = self._push_derived('ApiFirst', 'ApiBase')
        self.assertEqual((again, bool(base.exists())), (first, False), 'the element is updated in place and its former part goes')
        self.assertTrue(again.derived_from_model.exists() and other.derived_from_model.exists())

    def test_a_record_that_is_shown_shows_no_hidden_record_it_links(self):
        """A link made while the other record was published stays, and what it leads to is shown only while the reader may see it."""
        base = self._model('ApiWithdrawnBase', self.bob, 'published')
        parameter = self.env['tvbo.parameter'].create({'name': 'ApiWithdrawnBaseParameter'})
        share = self.Share.search([('dynamics_id', '=', base.id)])
        share.hold([parameter])
        derived = self._push_derived('ApiDerivedFromPublished', 'ApiWithdrawnBase')
        self.assertEqual(derived.derived_from_model, base)
        derived.parameters = parameter
        self.authenticate('api_alice', 'api_alice')
        paths = [path % derived.id for path in ('/api/tvbo/v1/models/%d?format=json', '/tvbo/kg/dynamics/%d/json', '/tvbo/kg/dynamics/%d/yaml', '/tvbo/api/kg/dynamics/%d', '/tvbo/kg/dynamics/%d')]

        def naming_the_base():
            return [path for path in paths if 'ApiWithdrawnBase' in self._get(path).text]

        shown = naming_the_base()
        share.withdraw()
        self.assertEqual((shown, naming_the_base()), (paths, []))
        self.assertEqual(self._get('/tvbo/api/kg/dynamics/%d' % derived.id).json()['parameters'], [], 'not even the IDs of what is hidden')

    def test_a_link_is_not_followed_to_or_through_a_hidden_record(self):
        """A network's YAML names no atlas its reader may not see, and the Knowledge Graph draws no path through a hidden parcellation."""
        hidden_atlas, atlas = self.env['tvbo.brain_atlas'].create([{'name': 'ApiHiddenAtlas'}, {'name': 'ApiAtlasBehind'}])
        of_hidden = self.env['tvbo.parcellation'].create({'label': 'ApiParcellationOfHidden', 'atlas': hidden_atlas.id})
        network = self.env['tvbo.network'].create({'label': 'ApiNetworkOfHidden', 'parcellation': of_hidden.id})
        between = self.env['tvbo.parcellation'].create({'label': 'ApiParcellationBetween', 'atlas': atlas.id})
        self.env['tvbo.network'].create({'label': 'ApiNetworkThrough', 'parcellation': between.id})
        share = self.Share.search([('dynamics_id', '=', self._model('ApiHolder', self.bob, 'published').id)])
        share.hold([hidden_atlas, between])

        def named():
            behind = next(item for item in self._get('/tvbo/api/kg/data?entity=atlas').json() if item['id'] == atlas.id)
            return 'ApiHiddenAtlas' in self._get(f'/tvbo/kg/network/{network.id}/yaml').text, 'network' in behind['used_by']

        shown = named()
        share.withdraw()
        self.assertEqual((shown, named()), ((True, True), (False, False)))

    def test_push_visibility_query_param_requests_review(self):
        r = self._post('/api/tvbo/v1/models?visibility=shared', 'name: ApiSharedViaQuery\nlabel: S\n')
        self.assertEqual(r.status_code, 201)
        self.assertIn('publication', r.json(), '?visibility= requests publication')
        self.assertEqual(r.json()['visibility'], 'private', 'public only after peer review')

    def test_push_invalid_returns_422(self):
        r = self._post('/api/tvbo/v1/models', '- not\n- a mapping\n')
        self.assertEqual(r.status_code, 422)

    # ------------------------------------------------------------------ #
    # Experiments
    # ------------------------------------------------------------------ #
    def test_the_knowledge_graph_lists_no_draft_of_another_user(self):
        self._exp('PageDraftOfBob', self.bob, 'draft')
        self._exp('PagePublishedOfBob', self.bob, 'published')
        listed = self._get('/tvbo/api/kg/data', headers={}).text
        self.assertIn('PagePublishedOfBob', listed)
        self.assertNotIn('PageDraftOfBob', listed)
        self.assertEqual(self.url_open('/tvbo/studies', allow_redirects=False).status_code, 301)

    def test_experiments_list_excludes_others_private(self):
        a_exp = self._exp('api_exp_alice', self.alice, 'draft')
        b_exp = self._exp('api_exp_bob', self.bob, 'draft')
        pub_exp = self._exp('api_exp_public')  # no share -> public
        ids = {e['id'] for e in self._get('/api/tvbo/v1/experiments').json()['data']}
        self.assertIn(a_exp.id, ids, 'own private experiment listed')
        self.assertIn(pub_exp.id, ids, 'public experiment listed')
        self.assertNotIn(b_exp.id, ids, "others' private experiment hidden")
