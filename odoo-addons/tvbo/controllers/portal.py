# -*- coding: utf-8 -*-
"""Portal pages: the dashboard everyone lands on after login, and the elements users save.

- ``/my``                   the dashboard, built from widgets each user arranges
- ``/my/models``            the models and experiments the user saved
- ``/my/shared``            what other users shared with them
- submit, share, delete     what only the owner of a saved element does with it

Ownership and state live in the platform-only ``tvbo.model_share`` table (see models/model_sharing.py), whose rows these pages list; the schema records carry none of it. Reads use ``sudo()``, every query is scoped by owner or collaborator, and each action verifies ownership first.
"""
from datetime import timedelta

from odoo import fields, http
from odoo.exceptions import ValidationError
from odoo.http import request

from odoo.addons.portal.controllers.portal import CustomerPortal
from odoo.addons.website.controllers.main import Website


class TVBOLogin(Website):

    def _login_redirect(self, uid, redirect=None):
        """Everyone lands on the dashboard after logging in, unless the login link names a page."""
        if not redirect and request.params.get('login_success'):
            redirect = '/my'
        return super()._login_redirect(uid, redirect=redirect)


class TVBODashboard(CustomerPortal):

    @http.route()
    def home(self, **kw):
        """The dashboard: the user's widgets in their order, and the ones they can still add."""
        widgets, spare_widgets = request.env.user._dashboard_layout()
        return request.render('tvbo.portal_dashboard', {**self._prepare_portal_layout_values(), 'widgets': widgets, 'spare_widgets': spare_widgets})

    @http.route('/my/dashboard/widgets', type='jsonrpc', auth='user', csrf=False)
    def save_widgets(self, keys=None, **kw):
        """Store the caller's widget arrangement; no keys goes back to the defaults."""
        request.env.user._set_dashboard_keys(keys)
        return {'success': True, 'keys': request.env.user._dashboard_keys()}


class TVBOPortal(http.Controller):

    def _shares(self):
        return request.env['tvbo.model_share'].sudo()

    # ------------------------------------------------------------------ #
    # Pages
    # ------------------------------------------------------------------ #
    def _elements_page(self, template, domain):
        """The page *template* with the sharing entries that match *domain*, last changed first; the login page for a visitor."""
        if request.env.user._is_public():
            return request.redirect(f'/web/login?redirect={request.httprequest.path}')
        return request.render(template, {'shares': self._shares().search(domain, order='write_date desc')})

    @http.route('/my/models', type='http', auth='public', website=True)
    def my_models(self, **kw):
        """The models and experiments the user saved."""
        return self._elements_page('tvbo.portal_my_models', [('owner_user_id', '=', request.env.user.id)])

    @http.route('/my/shared', type='http', auth='public', website=True)
    def shared_with_me(self, **kw):
        """What other users shared with this user directly."""
        return self._elements_page('tvbo.portal_shared_with_me', [('shared_user_ids', 'in', request.env.user.id)])

    # ------------------------------------------------------------------ #
    # What only the owner does with a saved element
    # ------------------------------------------------------------------ #
    def _owned_share(self, share_id):
        """The sharing entry *share_id* if the caller owns it, else None."""
        return self._shares().search([('id', '=', share_id), ('owner_user_id', '=', request.env.user.id)]) or None

    @http.route('/my/models/<int:share_id>/submit', type='jsonrpc',
                auth='user', csrf=False)
    def submit_for_review(self, share_id, **kw):
        """Validate the element and queue it for review, which a reviewer decides. Answers with the validation report, so that the page can show what did not pass."""
        share = self._owned_share(share_id)
        if share is None:
            return {'success': False, 'error': 'not found or not owner'}
        result = share.submit_for_review()
        return {
            'success': result.get('success', False),
            'state': result.get('state'),
            'message': result.get('message'),
            'report': result.get('report'),
        }

    @http.route('/my/models/<int:share_id>/withdraw', type='jsonrpc',
                auth='user', csrf=False)
    def withdraw(self, share_id, **kw):
        """Pull a submission or a published element back to a private draft (owner)."""
        share = self._owned_share(share_id)
        if share is None:
            return {'success': False, 'error': 'not found or not owner'}
        share.withdraw()
        return {'success': True, 'state': share.publication_state}

    @http.route('/my/models/<int:share_id>/share', type='jsonrpc',
                auth='user', csrf=False)
    def share_with(self, share_id, login=None, **kw):
        """Peer-to-peer share this element with one person by login/email (owner)."""
        share = self._owned_share(share_id)
        if share is None:
            return {'success': False, 'error': 'not found or not owner'}
        target = share._resolve_user(login)
        if not target:
            return {'success': False, 'error': 'no user with that login or email'}
        if target.id == request.env.user.id:
            return {'success': False, 'error': 'this is already yours'}
        share.share_with_users(target)
        return {'success': True, 'user': target.name,
                'count': share.shared_user_count}

    @http.route('/my/models/<int:share_id>/unshare', type='jsonrpc',
                auth='user', csrf=False)
    def unshare(self, share_id, user_id=None, **kw):
        """Revoke a collaborator's peer-to-peer access (owner)."""
        share = self._owned_share(share_id)
        if share is None:
            return {'success': False, 'error': 'not found or not owner'}
        user = request.env['res.users'].sudo().browse(int(user_id)) if user_id else None
        if not user or not user.exists():
            return {'success': False, 'error': 'unknown user'}
        share.unshare_user(user)
        return {'success': True, 'count': share.shared_user_count}

    @http.route('/my/models/<int:share_id>/delete', type='jsonrpc',
                auth='user', csrf=False)
    def delete(self, share_id, **kw):
        """Delete one of the caller's own saved elements."""
        share = self._owned_share(share_id)
        if share is None:
            return {'success': False, 'error': 'not found or not owner'}
        share.delete_elements()
        return {'success': True}

    # ------------------------------------------------------------------ #
    # API keys (self-service) — for the Python REST client
    # ------------------------------------------------------------------ #
    @http.route('/my/api-keys', type='http', auth='public', website=True)
    def api_keys(self, **kw):
        """Manage personal API keys used by the tvbo Python client."""
        if request.env.user._is_public():
            return request.redirect('/web/login?redirect=/my/api-keys')
        keys = request.env['tvbo.api_key'].sudo().search(
            [('user_id', '=', request.env.user.id)], order='create_date desc')
        return request.render('tvbo.portal_api_keys', {
            'keys': keys,
            'base_url': request.env['ir.config_parameter'].sudo().get_param('web.base.url', '').rstrip('/'),
        })

    @http.route('/my/api-keys/create', type='jsonrpc', auth='user', csrf=False)
    def api_key_create(self, name=None, expires_days=None, **kw):
        """Mint a key for the caller; returns the raw token once.

        ``expires_days`` (optional, int) sets an expiry that many days out; 0 or
        empty means the key never expires.
        """
        try:
            days = int(expires_days) if expires_days else 0
        except (TypeError, ValueError):
            days = 0
        expires = fields.Datetime.now() + timedelta(days=days) if days > 0 else False
        try:
            record, raw = request.env['tvbo.api_key'].sudo().generate(
                name, user=request.env.user, expires=expires)
        except ValidationError as exc:
            return {'success': False, 'error': exc.args[0] if exc.args else str(exc)}
        return {'success': True, 'id': record.id, 'name': record.name, 'key': raw}

    @http.route('/my/api-keys/<int:key_id>/revoke', type='jsonrpc', auth='user', csrf=False)
    def api_key_revoke(self, key_id, **kw):
        """Revoke (delete) one of the caller's own keys."""
        key = request.env['tvbo.api_key'].sudo().browse(key_id)
        if not key.exists() or key.user_id.id != request.env.user.id:
            return {'success': False, 'error': 'not found or not owner'}
        key.unlink()
        return {'success': True}
