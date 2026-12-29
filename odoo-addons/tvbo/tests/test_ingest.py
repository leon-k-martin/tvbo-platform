# -*- coding: utf-8 -*-
"""Regression tests for the KG ground-truth ingestion (models/ingest.py).

Each test pins a specific bug fixed while making the KG complete, so it cannot
silently come back:

  • non-finite floats (Infinity) must not break Postgres json columns
  • the seed is idempotent (external-id markers) and never duplicates
  • a non-unique natural key (two experiments with id=1) must not collapse rows
  • a dangling marker (row gone) self-heals instead of becoming a permanent gap
  • registry categories must all be ingested (the software outage)
  • date/datetime must serialize over the API (SimulationTool.date_created)

    odoo -u tvbo --test-enable --test-tags /tvbo --stop-after-init
"""
import json
from datetime import date
from unittest.mock import patch

from tvbo_ui import bibliography

from odoo.tests import tagged
from odoo.tests.common import HttpCase, TransactionCase

from odoo.addons.tvbo.controllers.records import _resolve_record_deep
from odoo.addons.tvbo.models import ingest
from odoo.addons.tvbo.models.ingest import _json_safe, _xmlid


class TestJsonSafe(TransactionCase):
    """Pure-function guard for the Infinity-in-json fix."""

    def test_non_finite_floats_become_string_tokens(self):
        self.assertEqual(_json_safe(float('inf')), 'Infinity')
        self.assertEqual(_json_safe(float('-inf')), '-Infinity')
        self.assertEqual(_json_safe(float('nan')), 'NaN')

    def test_finite_and_non_floats_unchanged(self):
        self.assertEqual(_json_safe(1.5), 1.5)
        self.assertEqual(_json_safe(3), 3)
        self.assertEqual(_json_safe('x'), 'x')
        self.assertIsNone(_json_safe(None))

    def test_recurses_into_dicts_and_lists(self):
        out = _json_safe({'a': float('inf'), 'b': [1.0, float('-inf')], 'c': {'d': float('nan')}})
        self.assertEqual(out, {'a': 'Infinity', 'b': [1.0, '-Infinity'], 'c': {'d': 'NaN'}})

    def test_xmlid_is_deterministic_and_sanitized(self):
        self.assertEqual(_xmlid('Dynamics', 'KIonEx'), 'dynamics_kionex')
        self.assertEqual(_xmlid('SimulationTool', 'AUTO-07p'), 'simulationtool_auto_07p')
        # category-prefixed, so same entry name in two categories never collides
        self.assertNotEqual(_xmlid('Study', 'X'), _xmlid('Network', 'X'))


class TestStoredShape(TransactionCase):

    def test_a_number_nobody_gave_is_absent_from_the_record_read_back(self):
        """Odoo reads an unset number as 0, which tvbo would take for an interval of no steps; a 0 someone gave stays."""
        Stage = self.env['tvbo.optimization_stage']
        number = next(name for name, field in Stage._fields.items() if field.type in ('integer', 'float') and field.store and name != 'id' and field.default is None)
        self.assertNotIn(number, _resolve_record_deep(Stage.create({'name': 'unset'})))
        self.assertEqual(_resolve_record_deep(Stage.create({'name': 'given', number: 0}))[number], 0)


class TestBibliography(TransactionCase):
    """A study's details as the bib that ships with tvbo gives them."""

    def test_details_are_plain_text_without_abstract_or_file(self):
        jansen = bibliography.study('Jansen1993')
        self.assertEqual((jansen['venue'], jansen['type']), ('Biological Cybernetics', 'article'))
        self.assertEqual(ingest.study_details('Montbrio2015')['authors'], 'Montbrió, Ernest\nPazó, Diego\nRoxin, Alex')
        self.assertNotIn('abstract', jansen, 'publishers hold the copyright on abstracts')
        self.assertNotIn('file', bibliography.study('Cabral2011'), 'a local path from a reference manager')

    def test_unknown_citekey_has_no_details(self):
        self.assertEqual(bibliography.study('NoSuchStudy2099'), {})
        self.assertEqual(bibliography.study(None), {})


class TestCreateRecordResilience(TransactionCase):
    """Infinity reaches a real json column without aborting the insert."""

    def test_infinity_in_json_field_is_stored_not_fatal(self):
        # tvbo.range.hi/lo are fields.Json; raw float('inf') makes Postgres reject
        # the insert ('Token "Infinity" is invalid') and cascade. _json_safe must
        # turn it into a token so the record is created.
        rid = ingest._create_record(
            self.env, 'tvbo.range', {'hi': float('inf'), 'lo': float('-inf')}, {})
        self.assertTrue(rid, 'record with an infinite bound must still be created')
        rec = self.env['tvbo.range'].browse(rid)
        self.assertEqual(rec.hi, 'Infinity')
        self.assertEqual(rec.lo, '-Infinity')


class TestRegistryCoverage(TransactionCase):
    """Every registry category must be ingested — the software-bug guard."""

    def test_all_categories_covered(self):
        self.assertEqual(ingest.registry_coverage(), [],
                         'a registry category nothing ingests would be invisible in the KG')

    def test_dropping_a_category_is_flagged(self):
        original = ingest._INGEST
        try:
            ingest._INGEST = [p for p in original if p[1] != 'SimulationTool']
            uncovered = ingest.registry_coverage()
            self.assertTrue(any(u['category'] == 'SimulationTool' for u in uncovered),
                            'removing SimulationTool from _INGEST must be flagged')
        finally:
            ingest._INGEST = original


class TestKgCompleteness(TransactionCase):
    """The verdict the deploy banner, /kg/health and CI all rely on."""

    def test_verdict_and_shape(self):
        comp = ingest.kg_completeness(self.env)
        self.assertIn(comp['verdict'], ('KG_OK', 'KG_DEGRADED', 'KG_EMPTY', 'KG_UNKNOWN'))
        cats = comp['categories']
        for _, category in ingest._INGEST:
            self.assertIn(category, cats)
            self.assertIn('expected', cats[category])
            self.assertIn('actual', cats[category])

    def test_no_natural_key_collision(self):
        # Each ground-truth entry owns exactly one external id pointing at one row;
        # markers collapsing onto a shared row is the id=1 bug (record_id not unique).
        IMD = self.env['ir.model.data'].sudo()
        for pyd_cls, _ in ingest._INGEST:
            model = 'tvbo.' + ingest._camel_to_snake(pyd_cls)
            res_ids = IMD.search([
                ('module', '=', ingest._INGEST_MODULE), ('model', '=', model)]).mapped('res_id')
            self.assertEqual(len(res_ids), len(set(res_ids)),
                             '%s: two markers collapsed onto one row' % model)


class TestSeedIdempotency(TransactionCase):
    """Re-seeding every deploy must be a safe no-op, and self-heal gaps."""

    def test_reseed_creates_no_new_markers(self):
        IMD = self.env['ir.model.data'].sudo()
        dom = [('module', '=', ingest._INGEST_MODULE)]
        before = IMD.search_count(dom)
        ingest.seed_database(self.env)
        self.assertEqual(IMD.search_count(dom), before,
                         'an idempotent reseed must not create new markers')

    def test_dangling_marker_self_heals(self):
        IMD = self.env['ir.model.data'].sudo()
        marker = IMD.search([
            ('module', '=', ingest._INGEST_MODULE), ('model', '=', 'tvbo.dynamics')], limit=1)
        self.assertTrue(marker, 'expected seeded dynamics markers')
        name = marker.name
        # Dangle it: point the marker at a non-existent row (simulates a row removed
        # by an FK cascade that bypassed Odoo's ir.model.data cleanup).
        marker.write({'res_id': 999999999})
        ingest.seed_database(self.env)
        healed = IMD.search([('module', '=', ingest._INGEST_MODULE), ('name', '=', name)], limit=1)
        self.assertTrue(healed, 'dangling marker must be re-established, not left broken')
        self.assertTrue(self.env['tvbo.dynamics'].browse(healed.res_id).exists(),
                        'self-healed marker must point at a real row')

    def test_reseed_writes_studies_from_the_bib(self):
        """A curated study takes the bib's values, so a corrected bib reaches it; a study someone saved keeps its own and only fills the empty ones."""
        study = self.env['tvbo.study'].search([('citekey', '=', 'Jansen1995')], limit=1)
        study.write({'title': False, 'authors': False, 'year': 1990, 'type': False})
        saved = self.env['tvbo.study'].create({'citekey': 'Jansen1993', 'year': 1990})
        self.env['tvbo.model_share'].create({'study_id': saved.id, 'owner_user_id': self.env.user.id})
        ingest.seed_database(self.env)
        self.assertEqual((study.year, study.authors, study.type), (1995, 'Jansen, Ben H.\nRit, Vincent G.', 'article'))
        self.assertTrue(study.title.startswith('Electroencephalogram and visual evoked potential'))
        self.assertEqual((saved.year, saved.type), (1990, 'article'))

    def _forget(self, *names):
        """Make the seed take the ground truth of the records *names*, external-id names, for changed."""
        settings = self.env['ir.config_parameter']
        stored = json.loads(settings.get_param(ingest._STORED))
        settings.set_param(ingest._STORED, json.dumps({**stored, 'digests': {name: digest for name, digest in stored['digests'].items() if name not in names}}))

    def _curated(self, category, name):
        return self.env.ref(f'{ingest._INGEST_MODULE}.{_xmlid(category, name)}')

    def test_a_record_whose_ground_truth_changed_is_replaced_under_its_id(self):
        """Its page and what links it stay, its former parts go, and one that a user's record links stays with that record."""
        model = self._curated('Dynamics', 'JansenRit')
        former = model.parameters
        names, linked = former.mapped('name'), former[0]
        model.write({'description': 'Outdated'})
        theirs = self.env['tvbo.dynamics'].with_user(self.env.ref('base.user_admin')).sudo().create({'name': 'theirs', 'parameters': [(6, 0, linked.ids)]})
        self._forget('dynamics_jansenrit')
        ingest.seed_database(self.env)
        self.assertEqual(self._curated('Dynamics', 'JansenRit'), model)
        self.assertNotEqual(model.description, 'Outdated')
        self.assertEqual(sorted(model.parameters.mapped('name')), sorted(names))
        self.assertFalse(model.parameters & former)
        self.assertEqual((former.exists(), theirs.parameters), (linked, linked))
        theirs.unlink()
        ingest.seed_database(self.env)
        self.assertFalse(linked.exists(), 'a former part goes once the record that kept it is deleted')

    def test_a_name_in_a_replaced_record_links_no_former_part(self):
        experiment = self._curated('SimulationExperiment', 'RWW_BOLD_FC_Optimization')
        kept = {(marker.model, marker.res_id) for marker in self.env['ir.model.data'].search([('model', 'in', list(ingest.SCHEMA_MODELS))])}
        former = ingest._parts(experiment, kept)
        self._forget('simulationexperiment_rww_bold_fc_optimization')
        ingest.seed_database(self.env)
        self.assertTrue(former)
        self.assertFalse(former & ingest._parts(experiment, kept))

    def test_a_name_means_what_the_record_itself_defines(self):
        """Also where the definition comes after the name, and where another record defines the same name."""
        self.env['tvbo.function'].create({'name': 'probe', 'description': 'of another record'})
        made = {ingest.MADE: []}
        record = ingest._create_record(self.env, 'tvbo.simulation_experiment', {'id': 4243, 'label': 'names', 'observations': {'o': {'name': 'o', 'pipeline': [{'name': 'call', 'function': 'probe'}]}}, 'functions': {'probe': {'name': 'probe', 'description': 'its own'}}}, made)
        experiment = self.env['tvbo.simulation_experiment'].browse(record)
        self.assertEqual(experiment.observations.pipeline.function, experiment.functions)
        self.assertEqual(experiment.functions.description, 'its own')
        self.assertEqual(len([row for row in made[ingest.MADE] if row._name == 'tvbo.function']), 1)

    def test_a_record_that_cannot_be_replaced_is_reported_and_kept(self):
        model = self._curated('Dynamics', 'JansenRit')
        self._forget('dynamics_jansenrit')
        with patch.object(ingest, 'take_over', side_effect=ValueError('refused')):
            ingest.seed_database(self.env)
        self.assertTrue(model.exists().parameters)
        self.assertEqual(ingest.kg_completeness(self.env)['verdict'], 'KG_DEGRADED')
        ingest.seed_database(self.env)
        self.assertEqual(ingest.kg_completeness(self.env)['verdict'], 'KG_OK')

    def test_a_record_whose_ground_truth_is_the_same_keeps_its_parts(self):
        parts = self._curated('Dynamics', 'JansenRit').parameters
        ingest.seed_database(self.env)
        self.assertEqual(self._curated('Dynamics', 'JansenRit').parameters, parts)

    def test_a_replaced_record_has_the_zeros_and_no_number_nobody_gave(self):
        from tvbo.explore import database
        name, zero = next((name, item['name']) for name, path in ingest._entries(database, 'Dynamics') for item in ingest._items(ingest._ground_truth(str(path), 'Dynamics').get('parameters')) if item.get('value') == 0)
        self._forget(_xmlid('Dynamics', name))
        ingest.seed_database(self.env)
        parameter = self._curated('Dynamics', name).parameters.filtered(lambda parameter: parameter.name == zero)
        self.assertEqual((parameter.value, parameter.value is False), (0, False))

    def test_a_record_tvbo_no_longer_has_is_deleted_unless_a_record_links_it(self):
        rows = self.env['tvbo.network'].create([{'label': 'dropped'}, {'label': 'dropped but used'}])
        self.env['ir.model.data'].create([{'module': ingest._INGEST_MODULE, 'name': f'network_dropped_{row.id}', 'model': row._name, 'res_id': row.id, 'noupdate': True} for row in rows])
        user = self.env['tvbo.simulation_experiment'].with_user(self.env.ref('base.user_admin')).sudo().create({'record_id': 4242, 'label': 'theirs', 'network': rows[1].id})
        ingest.seed_database(self.env)
        self.assertEqual((rows.exists(), user.network), (rows[1], rows[1]))

    def test_code_of_tvbo_is_named_where_the_library_names_it(self):
        named = self.env['tvbo.callable'].search([('module', '=like', 'tvbo.%')], limit=1)
        self.env['tvbo.callable'].with_user(self.env.ref('base.user_admin')).sudo().create({'name': named.name, 'module': 'tvbo.run'})
        saved, own = self.env['tvbo.callable'].create([{'name': named.name, 'module': 'tvbo.moved.away'}, {'name': 'mine', 'module': 'tvbo.moved.away'}])
        ingest._readdress_code(self.env)
        self.assertEqual((saved.module, own.module), (named.module, 'tvbo.moved.away'))


@tagged('post_install', '-at_install')
class TestJsonResponseDates(HttpCase):
    """SimulationTool.date_created must not 500 the KG endpoints."""

    def test_date_serializes(self):
        tool = self.env['tvbo.simulation_tool'].create({'name': 'date_probe', 'date_created': date(2020, 1, 2)})
        self.env.flush_all()
        resp = self.url_open(f'/tvbo/api/kg/software/{tool.id}', timeout=120)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'2020-01-02', resp.content)
