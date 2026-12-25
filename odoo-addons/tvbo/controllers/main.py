# -*- coding: utf-8 -*-
import json
from odoo import http
from odoo.http import request

from .visibility import visible, visible_record, visible_records


class TVBOWebsite(http.Controller):

    @http.route('/', type='http', auth='public', website=True)
    def index(self, **kw):
        """TVBO Database homepage."""
        return request.render('tvbo.tvbo_homepage_view', {})

    @http.route('/tvbo/about', type='http', auth='public', website=True)
    def about(self, **kw):
        """About TVB-O — the framework, prior-work landscape, team and funding."""
        return request.render('tvbo.tvbo_about_view', {})

    @http.route('/tvbo/models', type='http', auth='public', website=True)
    def models(self, **kw):
        """List neural models: the public ground-truth DB plus published user
        models, plus anything the caller owns or that was shared with them.

        Non-public user-saved models are excluded so they never leak into the
        public gallery — their owner finds them under /my/models instead.
        """
        models = visible_records('tvbo.dynamics')
        return request.render('tvbo.tvbo_models_list', {
            'models': models,
        })

    @http.route('/tvbo/model/<int:model_id>', type='http', auth='public', website=True)
    def model_detail(self, model_id, **kw):
        """Show detailed neural model information.

        A saved model that is not published is shown to its owner and to those it is shared with.
        """
        model = visible_record('tvbo.dynamics', model_id)
        if not model:
            return request.not_found()
        hidden_ids = request.env['tvbo.model_share'].hidden_ids()
        return request.render('tvbo.tvbo_model_detail', {
            'model': model,
            'parameters': visible(model.parameters, hidden_ids),
            'state_variables': visible(model.state_variables, hidden_ids),
            'share': request.env['tvbo.model_share'].sudo().search([('dynamics_id', '=', model.id)]),
        })

    @http.route('/tvbo/integrators', type='http', auth='public', website=True)
    def integrators(self, **kw):
        """List the integrators the visitor may see."""
        integrators = visible_records('tvbo.integrator')
        return request.render('tvbo.tvbo_integrators_list', {
            'integrators': integrators,
        })

    @http.route('/tvbo/networks', type='http', auth='public', website=True)
    def networks(self, **kw):
        """List the connectivity networks the visitor may see."""
        networks = visible_records('tvbo.network')
        return request.render('tvbo.tvbo_networks_list', {
            'networks': networks,
        })

    @http.route('/tvbo/studies', type='http', auth='public', website=True)
    def studies(self, **kw):
        """List the experiments the visitor may see: the curated and the published ones, and their own."""
        studies = visible_records('tvbo.simulation_experiment')
        return request.render('tvbo.tvbo_studies_list', {
            'studies': studies,
        })

    @http.route('/tvbo/kg', type='http', auth='public', website=True)
    def knowledge_graph(self, **kw):
        """Knowledge Graph Browser - API-powered search interface."""
        return request.render('tvbo.tvbo_kg_browser', {})

    @http.route('/tvbo/agents', type='http', auth='public', website=True)
    def agentic_coding(self, **kw):
        """Agentic Coding with TVBO — high-level intro for all user groups."""
        return request.render('tvbo.tvbo_agents_page', {})
