# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request

from .ui import bundle_version

_LISTS = {'/tvbo/models': 'dynamics', '/tvbo/models/shared': 'dynamics', '/tvbo/networks': 'network', '/tvbo/integrators': 'integrator', '/tvbo/studies': 'experiment'}
"""The former list pages, each with the Knowledge Graph's class of what it listed."""


class TVBOWebsite(http.Controller):

    @http.route('/', type='http', auth='public', website=True)
    def index(self, **kw):
        """TVBO Database homepage."""
        return request.render('tvbo.tvbo_homepage_view', {'ui_version': bundle_version('tvbo-ui.css')})

    @http.route('/tvbo/about', type='http', auth='public', website=True)
    def about(self, **kw):
        """About TVB-O — the framework, prior-work landscape, team and funding."""
        return request.render('tvbo.tvbo_about_view', {})

    @http.route(list(_LISTS), type='http', auth='public', website=True)
    def former_list(self, **kw):
        """A former list page, which the Knowledge Graph shows with that class ticked."""
        return request.redirect(f"/tvbo/kg?class={_LISTS[request.httprequest.path.rstrip('/')]}", code=301)

    @http.route('/tvbo/model/<int:model_id>', type='http', auth='public', website=True)
    def former_model_page(self, model_id, **kw):
        """A former address of a model's page."""
        return request.redirect(f'/tvbo/kg/dynamics/{model_id}', code=301)

    @http.route('/tvbo/kg', type='http', auth='public', website=True)
    def knowledge_graph(self, **kw):
        """Knowledge Graph Browser - API-powered search interface."""
        return request.render('tvbo.tvbo_kg_browser', {'ui_version': bundle_version('explorer.js')})

    @http.route('/tvbo/agents', type='http', auth='public', website=True)
    def agentic_coding(self, **kw):
        """Agentic Coding with TVBO — high-level intro for all user groups."""
        return request.render('tvbo.tvbo_agents_page', {})
