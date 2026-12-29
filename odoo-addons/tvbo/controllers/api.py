# -*- coding: utf-8 -*-
"""Authenticated REST API for the tvbo Python client.

Bearer-token auth using personal API keys (minted at /my/api-keys). Lets a user
read and push their saved + shared models (Dynamics) and SimulationExperiments
from Python.

    GET  /api/tvbo/v1/models                 list accessible models
    GET  /api/tvbo/v1/models/<id>            one model  (?format=yaml|json, default yaml)
    POST /api/tvbo/v1/models                 push a model (YAML or JSON body)
    GET  /api/tvbo/v1/experiments            list accessible experiments
    GET  /api/tvbo/v1/experiments/<id>       one experiment (?format=yaml|json)
    POST /api/tvbo/v1/experiments            push an experiment

Access mirrors the portal: curated records are public; a saved record and the records made for it are visible to its owner, to those it is shared with and, once published, to everyone. Enforced here in the controller, since the schema entities carry no platform fields.
"""
import json

from .assets import json_payload
from .records import validate_record
from .visibility import visible_record, visible_records
from ..models.model_sharing import NameTaken

from odoo import http
from odoo.http import request


def _act_as_key_user():
    """The user of the key in an ``Authorization: Bearer <key>`` header, as whom the request then acts, or None."""
    auth = request.httprequest.headers.get('Authorization', '')
    if not auth.startswith('Bearer '):
        return None
    user = request.env['tvbo.api_key'].sudo().verify(auth[7:].strip())
    if user:
        request.update_env(user=user.id)
    return user or None


class TVBOApi(http.Controller):

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #
    def _resp(self, data, status=200):
        return json_payload(data, status=status)

    def _yaml(self, text, filename):
        return request.make_response(text, headers=[
            ('Content-Type', 'application/x-yaml; charset=utf-8'),
            ('Content-Disposition', f'attachment; filename="{filename}.yaml"'),
        ])

    def _unauthorized(self):
        return self._resp(
            {'error': 'unauthorized', 'detail': 'Provide a valid Bearer API key.'},
            status=401)

    def _shares(self):
        return request.env['tvbo.model_share'].sudo()

    # ------------------------------------------------------------------ #
    # Models
    # ------------------------------------------------------------------ #
    @http.route('/api/tvbo/v1/models', type='http', auth='public',
                methods=['GET', 'POST'], csrf=False)
    def models(self, **kw):
        user = _act_as_key_user()
        if not user:
            return self._unauthorized()
        if request.httprequest.method == 'POST':
            return self._push('Dynamics')
        shares = self._shares().search([('dynamics_id', '!=', False), *self._shares().visible_shares_domain()])
        items = [{
            'id': s.dynamics_id.id,
            'name': s.dynamics_id.name,
            'label': s.dynamics_id.label,
            'description': s.dynamics_id.description,
            'visibility': s.visibility,           # legacy: shared iff published
            'publication_state': s.publication_state,
            'access_scope': s.access_scope,
            'owner': s.owner_user_id.name,
            'mine': s.owner_user_id.id == user.id,
        } for s in shares]
        return self._resp({'data': items})

    @http.route('/api/tvbo/v1/models/<int:model_id>', type='http', auth='public',
                methods=['GET'], csrf=False)
    def model_detail(self, model_id, format='yaml', **kw):
        user = _act_as_key_user()
        if not user:
            return self._unauthorized()
        return self._serialized('tvbo.dynamics', model_id, format, f'model_{model_id}')

    # ------------------------------------------------------------------ #
    # Experiments
    # ------------------------------------------------------------------ #
    @http.route('/api/tvbo/v1/experiments', type='http', auth='public',
                methods=['GET', 'POST'], csrf=False)
    def experiments(self, **kw):
        user = _act_as_key_user()
        if not user:
            return self._unauthorized()
        if request.httprequest.method == 'POST':
            return self._push('SimulationExperiment')
        exps = visible_records('tvbo.simulation_experiment')
        # Experiments are identified by ``label`` (the model has no ``name`` field).
        items = [{
            'id': e.id, 'label': e.label, 'description': e.description,
        } for e in exps]
        return self._resp({'data': items})

    @http.route('/api/tvbo/v1/experiments/<int:experiment_id>', type='http',
                auth='public', methods=['GET'], csrf=False)
    def experiment_detail(self, experiment_id, format='yaml', **kw):
        user = _act_as_key_user()
        if not user:
            return self._unauthorized()
        return self._serialized('tvbo.simulation_experiment', experiment_id, format, f'experiment_{experiment_id}')

    def _serialized(self, model_name, rec_id, fmt, filename):
        from tvbo.specify.records import to_yaml
        record = visible_record(model_name, rec_id)
        if not record:
            return self._resp({'error': 'not_found'}, status=404)
        obj, errors = validate_record(record)
        if errors:
            return self._resp({'error': 'validation_error', 'errors': errors}, status=422)
        if fmt == 'json':
            return self._resp(
                {'data': obj.model_dump(mode='json', by_alias=True, exclude_none=True)})
        return self._yaml(to_yaml(obj), filename)

    # ------------------------------------------------------------------ #
    # Push (save from Python)
    # ------------------------------------------------------------------ #
    def _save(self, obj, replace):
        """The sharing entry of *obj*, saved over the user's own element whose id is *replace*, or without one over their draft of its name."""
        shares = self._shares()
        if replace:
            share = next((share for share in shares.owned(shares.saved_model(obj)) if str(share.target.id) == str(replace)), None)
            if not share:
                raise ValueError('replace names no element of yours.')
            return shares.save_element(obj, share.target.id)
        try:
            return shares.save_element(obj)
        except NameTaken as taken:
            if taken.share.publication_state in ('in_review', 'published'):
                raise
            return shares.save_element(obj, taken.share.target.id)

    def _push(self, class_name):
        """Save the pushed record as a private draft of the request's user, in place of their own element whose id is ``replace``, or without one of their draft of the same name (``ModelShare.save_element``). An element of that name that is published or in review is replaced only by its id, since that takes it back to draft: 409 names it otherwise. ``?visibility=shared`` (or ``public``, ``publish``) submits it for review as well, which never makes it public by itself, and ``share_with`` (logins or emails, separated by commas) shares it with these people."""
        from ..models import pydantic_loader

        raw = request.httprequest.get_data(as_text=True) or ''
        ctype = request.httprequest.content_type or ''
        _publish_words = ('shared', 'public', 'publish')
        qs_vis = (request.httprequest.args.get('visibility') or '').lower()
        publish_intent = qs_vis in _publish_words
        share_with = request.httprequest.args.get('share_with') or ''
        replace = request.httprequest.args.get('replace')
        try:
            if 'json' in ctype:
                payload = json.loads(raw) if raw else {}
                if isinstance(payload, dict) and str(payload.get('visibility', '')).lower() in _publish_words:
                    publish_intent = True
                if isinstance(payload, dict) and payload.get('replace'):
                    replace = payload['replace']
                if isinstance(payload, dict) and payload.get('share_with'):
                    sw = payload['share_with']
                    share_with = sw if isinstance(sw, str) else ','.join(sw)
                if isinstance(payload, dict) and 'yaml' in payload:
                    obj = pydantic_loader.loads(payload['yaml'], class_name)
                else:
                    spec = payload.get('spec', payload) if isinstance(payload, dict) else payload
                    obj = pydantic_loader.validate(spec, class_name, drop_unknown=True)
            else:
                obj = pydantic_loader.loads(raw, class_name)
        except Exception as exc:  # noqa: BLE001
            return self._resp({'error': 'validation_error', 'detail': str(exc)}, status=422)

        # One savepoint for the element and its collaborators: a push that fails keeps what was stored.
        try:
            with request.env.cr.savepoint():
                share = self._save(obj, replace)
                # Peer-to-peer share with named collaborators (instant, no review).
                collaborators = self._shares().env['res.users']
                for term in [t.strip() for t in share_with.split(',') if t.strip()]:
                    collaborators |= self._shares()._resolve_user(term)
                if collaborators:
                    share.share_with_users(collaborators)
        except NameTaken as taken:
            other = taken.share
            return self._resp({'error': 'name_taken', 'detail': 'You already have this name. Change it, or add replace=<id> to replace that element, which takes it back to draft if it is published or in review.',
                               'id': other.target.id, 'url': other.page_url(), 'publication_state': other.publication_state}, status=409)
        except Exception as exc:  # noqa: BLE001 - savepoint rolled back; what was stored is intact
            return self._resp({'error': 'create_failed', 'detail': str(exc)}, status=422)

        outcome = share.submit_for_review() if publish_intent else None
        result = {'success': True, 'id': share.target.id, 'url': share.page_url(), 'name': share.target[share.target._rec_name],
                  'publication_state': share.publication_state,
                  'access_scope': share.access_scope,
                  'visibility': share.visibility}
        if outcome:
            result['publication'] = {k: outcome.get(k) for k in ('success', 'state', 'message')}
            if not outcome.get('success'):
                result['validation'] = outcome.get('report')
        return self._resp(result, status=201)
