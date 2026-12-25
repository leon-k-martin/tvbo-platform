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

from odoo.tests import tagged
from odoo.tests.common import HttpCase, new_test_user
from odoo.tools import mute_logger

from ..record_code import refuses_code_in_records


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
        self.assertNotEqual(r2.json()['id'], r1.json()['id'])
        again = [m for m in self._get('/api/tvbo/v1/models').json()['data'] if m['name'] == 'ApiPush']
        self.assertEqual(len(again), 1, 'replace-on-name: still exactly one')
        self.assertEqual(again[0]['label'], 'Two', 'updated in place')

    def test_an_equation_that_is_code_never_runs_when_a_model_is_written_as_code(self):
        """A pushed model whose equation is Python and not mathematics must not run on the server: tvbo refuses it, and with a tvbo that would run it the server writes no code at all."""
        mark = os.path.join(self.enterContext(tempfile.TemporaryDirectory()), 'mark')
        written, refused = (200, 422) if refuses_code_in_records() else (404, 404)
        for equation, status in (('-V', written), (f"V + 0*len(str(open('{mark}', 'w')))", refused)):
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
            bundle = self._get(f"/tvbo/api/configurator/experiment/{pushed.json()['id']}/bundle", headers={})
            self.assertEqual(bundle.status_code, 422)
            self.assertIn('holds code or names a file of its own', bundle.json()['error'])
        self.assertFalse(os.path.exists(made))

    def _save(self, **model):
        """What the builder's save answers for *model*, as the signed-in user."""
        body = json.dumps({'jsonrpc': '2.0', 'method': 'call', 'params': {'model_data': model}})
        return self._post('/tvbo/configurator/save', body, ctype='application/json', headers={}).json()['result']

    def test_a_save_from_the_builder_makes_a_private_draft_or_nothing(self):
        self.authenticate('api_alice', 'api_alice')
        state = {'name': 'x', 'symbol': 'x_1', 'unit': 'mV', 'coupling_variable': True, 'variable_of_interest': False, 'equation': {'lhs': 'Derivative(x, t)', 'rhs': '-a*x'}}
        derived = {'name': 'd', 'unit': 'Hz', 'equation': {'lhs': 'd', 'rhs': '2*x'}}
        model = {'system_type': 'discrete', 'parameters': [{'name': 'builder_only_a', 'symbol': 'alpha', 'value': 1.0, 'domain': {'lo': 0, 'hi': 2}}], 'derived_parameters': [{'name': 'b', 'unit': 'ms', 'equation': {'rhs': '2*a'}}], 'state_variables': [state], 'derived_variables': [derived], 'functions': [{'name': 'f', 'equation': {'rhs': '1/(1 + exp(-x))'}}]}
        saved = self._save(name='BuilderSaved', **model)
        self.assertTrue(saved['success'], saved)
        share = self.Share.search([('dynamics_id', '=', saved['model_id'])])
        self.assertEqual((share.owner_user_id, share.publication_state), (self.alice, 'draft'))
        stored = share.dynamics_id
        self.assertEqual((stored.parameters.domain.hi, stored.state_variables.equation.rhs, stored.state_variables.initial_value, stored.derived_variables.equation.rhs), (2, '-a*x', 0.1, '2*x'))
        variable = stored.state_variables
        self.assertEqual((stored.system_type.name, stored.parameters.symbol, variable.symbol, variable.unit, variable.coupling_variable, variable.variable_of_interest, stored.derived_variables.unit), ('discrete', 'alpha', 'x_1', 'mV', True, False, 'Hz'))
        self.assertEqual((stored.derived_parameters.unit, stored.derived_parameters.equation.rhs, stored.functions.equation.rhs), ('ms', '2*a', '1/(1 + exp(-x))'))
        self.assertEqual(len(share.part_ids), 10, 'every record made for the model is its part')
        with patch.object(type(self.Share), 'create', side_effect=ValueError('no owner could be recorded')), mute_logger('odoo.addons.tvbo.controllers.model_configurator'):
            failed = self._save(name='BuilderFailed', **model)
        self.assertFalse(failed['success'])
        self.assertFalse(self.Dyn.search([('name', '=', 'BuilderFailed')]), 'a failed save leaves no model without an owner')
        self.assertEqual(self.env['tvbo.parameter'].search_count([('name', '=', 'builder_only_a')]), 1, 'nor the parts made for it')
        from_the_library = self.env['tvbo.function'].create({'name': 'linked_from_the_library'})
        stored.functions += from_the_library
        self.assertEqual(self._save(name='BuilderSaved', parameters=[{'name': 'builder_only_b', 'value': 2.0}])['model_id'], saved['model_id'])
        self.assertTrue(from_the_library.exists(), 'a record the model only linked is not deleted with the children made for it')
        stored.invalidate_recordset()
        self.assertEqual((stored.parameters.mapped('name'), len(stored.state_variables)), (['builder_only_b'], 0))
        self.assertFalse(self.env['tvbo.parameter'].search_count([('name', '=', 'builder_only_a')]), 'the parts of the model it replaced are gone')

    def test_saving_over_a_reviewed_model_takes_it_back_to_draft(self):
        """What reviewers approved or are looking at is no longer what is stored; a model sent back with a note keeps the note."""
        self.authenticate('api_alice', 'api_alice')
        first = self._save(name='BuilderReviewed', description='as submitted')
        share = self.Share.search([('dynamics_id', '=', first['model_id'])])
        for state, after in (('published', 'draft'), ('in_review', 'draft'), ('changes_requested', 'changes_requested')):
            share.publication_state = state
            again = self._save(name='BuilderReviewed', description=f'changed while {state}')
            self.assertEqual(again['model_id'], first['model_id'])
            share.invalidate_recordset()
            self.assertEqual(share.publication_state, after)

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
            self.assertNotIn('ApiNestedModel', self._get('/tvbo/models', headers={}).text)
            self.assertNotIn('ApiNestedMethod', self._get('/tvbo/api/configurator/integrators', headers={}).text)
            self.assertEqual(self._get(f'/tvbo/model/{model.id}', headers={}).status_code, 404)
            share.share_with_users(self.bob)
            self.assertEqual((self._visible(model, self.bob), self._visible(model, public)), (True, False), 'shared with one person')
            share.unshare_user(self.bob)
            self.assertFalse(self._visible(model, self.bob))
            share.publication_state = 'published'
            self.assertTrue(self._visible(model, self.bob) and self._visible(network, public))
            self.assertEqual(self._get(f'/tvbo/model/{model.id}', headers={}).status_code, 200)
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
        self.assertFalse(first.exists() or base.exists(), 'the replaced element goes with its part')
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
        paths = [path % derived.id for path in ('/api/tvbo/v1/models/%d?format=json', '/tvbo/api/configurator/dynamics/%d', '/tvbo/api/configurator/instances/Dynamics/%d', '/tvbo/api/kg/dynamics/%d', '/tvbo/model/%d')] + ['/tvbo/api/configurator/dynamics']

        def naming_the_base():
            return [path for path in paths if 'ApiWithdrawnBase' in self._get(path).text]

        shown = naming_the_base()
        share.withdraw()
        self.assertEqual((shown, naming_the_base()), (paths, []))
        self.assertEqual(self._get('/tvbo/api/kg/dynamics/%d' % derived.id).json()['parameters'], [], 'not even the IDs of what is hidden')

    def test_a_link_is_not_followed_to_or_through_a_hidden_record(self):
        """The builder's network list names no atlas its reader may not see, and the Knowledge Graph draws no path through a hidden parcellation."""
        hidden_atlas, atlas = self.env['tvbo.brain_atlas'].create([{'name': 'ApiHiddenAtlas'}, {'name': 'ApiAtlasBehind'}])
        self.env['tvbo.parcellation'].create({'label': 'ApiParcellationOfHidden', 'atlas': hidden_atlas.id})
        between = self.env['tvbo.parcellation'].create({'label': 'ApiParcellationBetween', 'atlas': atlas.id})
        self.env['tvbo.network'].create({'label': 'ApiNetworkThrough', 'parcellation': between.id})
        share = self.Share.search([('dynamics_id', '=', self._model('ApiHolder', self.bob, 'published').id)])
        share.hold([hidden_atlas, between])

        def named():
            behind = next(item for item in self._get('/tvbo/api/kg/data?entity=atlas').json() if item['id'] == atlas.id)
            return 'ApiHiddenAtlas' in self._get('/tvbo/api/configurator/networks').text, 'network' in behind['used_by']

        shown = named()
        share.withdraw()
        self.assertEqual((shown, named()), ((True, True), (False, False)))

    def test_the_parts_of_a_model_saved_from_the_builder_are_seen_where_the_model_is(self):
        self.authenticate('api_alice', 'api_alice')
        saved = self._save(name='BuilderHolder', parameters=[{'name': 'builder_held_a', 'value': 1.0}])
        parameter = self.Dyn.browse(saved['model_id']).parameters
        self.assertEqual((self._visible(parameter, self.alice), self._visible(parameter, self.bob)), (True, False))
        self._save(name='BuilderHolder', parameters=[{'name': 'builder_held_b', 'value': 2.0}])
        self.assertFalse(self._visible(self.Dyn.browse(saved['model_id']).parameters, self.bob))
        self.assertEqual(len(self.Share.search([('dynamics_id', '=', saved['model_id'])]).part_ids), 1, 'the replaced parameter is no longer recorded')

    def test_a_save_from_the_builder_keeps_the_parts_of_a_pushed_model_hidden(self):
        base = self._push_derived('ApiPushedThenSaved', 'ApiPushedBase').derived_from_model
        self.authenticate('api_alice', 'api_alice')
        self._save(name='ApiPushedThenSaved', parameters=[{'name': 'pushed_then_saved', 'value': 1.0}])
        self.assertTrue(base.exists())
        self.assertFalse(self._visible(base, self.bob))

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
    def test_the_experiments_page_lists_no_draft_of_another_user(self):
        self._exp('PageDraftOfBob', self.bob, 'draft')
        self._exp('PagePublishedOfBob', self.bob, 'published')
        page = self._get('/tvbo/studies', headers={}).text
        self.assertIn('PagePublishedOfBob', page)
        self.assertNotIn('PageDraftOfBob', page)

    def test_experiments_list_excludes_others_private(self):
        a_exp = self._exp('api_exp_alice', self.alice, 'draft')
        b_exp = self._exp('api_exp_bob', self.bob, 'draft')
        pub_exp = self._exp('api_exp_public')  # no share -> public
        ids = {e['id'] for e in self._get('/api/tvbo/v1/experiments').json()['data']}
        self.assertIn(a_exp.id, ids, 'own private experiment listed')
        self.assertIn(pub_exp.id, ids, 'public experiment listed')
        self.assertNotIn(b_exp.id, ids, "others' private experiment hidden")
