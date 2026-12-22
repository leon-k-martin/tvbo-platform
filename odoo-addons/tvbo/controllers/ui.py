# -*- coding: utf-8 -*-
"""The shared TVBO editor (the ``tvbo-ui`` package) as a page of the platform.

The page, its bundle and the calls it makes all come from the installed ``tvbo_ui``. The calls are those of ``tvbo_ui.public``, the host for a server that strangers reach: they read the schema, the curated records and the visitor's experiment, and never render, evaluate or run it. Where ``tvbo_ui`` is not installed the page does not exist and nothing links to it.
"""
import importlib.util

from odoo import http
from odoo.http import request

from .assets import json_payload, static_response
from .kg_api import reads_ontology


def available():
    """Whether the editor is installed beside the platform."""
    return importlib.util.find_spec("tvbo_ui") is not None


class EditorController(http.Controller):

    @http.route("/tvbo/ui", type="http", auth="public", methods=["GET"], website=True)
    def page(self, **kw):
        """The editor. ``?experiment=<id>`` opens that record, ``?dynamics=<id>`` and the like start a new experiment from it, as the Experiment Builder's links do."""
        if not available():
            return request.not_found()
        from tvbo_ui import STATIC

        return request.render("tvbo.editor_page", {"version": int((STATIC / "index.js").stat().st_mtime)})

    @http.route("/tvbo/ui/static/<path:path>", type="http", auth="none", methods=["GET"], csrf=False)
    def static(self, path, **kw):
        if not available():
            return request.not_found()
        from tvbo_ui import STATIC

        return static_response(str(STATIC), path)

    @http.route("/tvbo/ui/<string:method>", type="http", auth="public", methods=["POST"], csrf=False)
    def call(self, method, **kw):
        """One call of the editor's host interface, its parameters as a JSON body; a refused call answers 400 with the reason in ``detail``. The calls that reach tvbo's ontology, which the whole process shares, wait for each other and for the pages that read it."""
        if not available():
            return request.not_found()
        from tvbo_ui import public
        from tvbo_ui.host import refusal

        if method not in public.METHODS:
            return json_payload({"detail": f"no such method: {method}"}, status=404)
        try:
            dispatch = reads_ontology(public.dispatch) if method in public.COMPUTING else public.dispatch
            return json_payload(dispatch(method, request.httprequest.get_json()))
        except Exception as err:  # noqa: BLE001 - every refusal is shown to the visitor beside what caused it
            return json_payload({"detail": refusal(err)}, status=400)
