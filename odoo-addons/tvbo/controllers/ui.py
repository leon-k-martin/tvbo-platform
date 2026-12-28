# -*- coding: utf-8 -*-
"""The Experiment Builder: the shared TVBO editor (the ``tvbo-ui`` package) as a page of the platform.

The page, its bundle and the calls it makes come from the installed ``tvbo_ui``. The calls are those of ``tvbo_ui.public``, the host for a server that strangers reach: they read the schema and the curated records, answer everything about the visitor's experiment from a limited process of its own, and never run it. Saving to an account is the platform's own.
"""
import logging
from urllib.parse import urlencode

import psycopg2
from odoo import http
from odoo.http import request
from tvbo_ui import STATIC, apart, public
from tvbo_ui.host import refusal

from ..models import pydantic_loader
from .assets import json_payload, static_response

_logger = logging.getLogger(__name__)


def capabilities():
    """What the editor can do here: what ``tvbo_ui.public`` offers, and ``push``, which saves to the account of whoever is signed in."""
    return public.capabilities() + ([] if request.env.user._is_public() else ["push"])


def push(spec, visibility, cls="SimulationExperiment", known=None):
    """Save *spec*, a record of the schema class *cls*, to the user's account (``ModelShare.save_element``), and with the *visibility* ``shared`` submit it for review. Answers with its ``id``, the ``url`` of its page and a ``message`` where the submission has something to say. An element of the same name that the user already has is replaced only if it is the one whose id the editor gives as *known*, since it was opened or saved there; any other is named under ``taken`` and nothing is saved."""
    if request.env.user._is_public():
        raise ValueError("Log in to save to your account.")
    record = pydantic_loader.validate(spec, cls)
    shares = request.env["tvbo.model_share"].sudo()
    if (other := shares.saved_as(record)) and other.target.id != known:
        return {"taken": {"id": other.target.id, "url": other.page_url(), "published": other.publication_state == "published"}}
    share = shares.save_element(record)
    outcome = share.submit_for_review() if visibility == "shared" else {}
    failed = [check["detail"] for check in outcome.get("report", {}).get("checks", []) if not check["ok"]]
    return {"id": share.target.id, "url": share.page_url(), "message": " ".join([outcome.get("message", ""), *failed]).strip()}


METHODS = {**public.METHODS, "capabilities": capabilities, "push": push}


def visitor():
    """The address the request comes from, as the proxy in front of the server gives it."""
    return request.httprequest.headers.get("X-Forwarded-For", "").split(",")[-1].strip() or request.httprequest.remote_addr


def bundle_version(name):
    """What a page puts behind the address of a bundle of ``tvbo_ui``, so a browser loads a new build once."""
    return int((STATIC / name).stat().st_mtime)


class EditorController(http.Controller):

    @http.route("/tvbo/configurator", type="http", auth="public", methods=["GET"], website=True)
    def page(self, **kw):
        """The editor. ``?experiment=<id>`` opens that record, ``?dynamics=<id>`` and the like start a new experiment from it. The process that computes for the editor starts with the page, since loading tvbo takes a while."""
        apart.start()
        login = "/web/login?" + urlencode({"redirect": request.httprequest.full_path.rstrip("?")}) if request.env.user._is_public() else None
        return request.render("tvbo.editor_page", {"login": login, "keep": f"tvbo-ui.session.{request.env.uid}", "version": bundle_version("index.js")})

    @http.route("/tvbo/ui/static/<path:path>", type="http", auth="none", methods=["GET"], csrf=False)
    def static(self, path, **kw):
        return static_response(str(STATIC), path)

    @http.route("/tvbo/ui/<string:method>", type="http", auth="public", methods=["POST"], csrf=False)
    def call(self, method, **kw):
        """One call of the editor's host interface, its parameters as a JSON body, which no form of another site can send; a refused call answers 400 with the reason in ``detail``."""
        if method not in METHODS:
            return json_payload({"detail": f"no such method: {method}"}, status=404)
        try:
            with apart.turn(visitor()), request.env.cr.savepoint():
                return json_payload(METHODS[method](**request.httprequest.get_json()))
        except psycopg2.OperationalError:
            raise  # Odoo tries the request again
        except psycopg2.Error:
            _logger.exception("The editor's call %s failed in the database", method)
            return json_payload({"detail": "The platform could not store this. Nothing was changed."}, status=400)
        except Exception as err:  # noqa: BLE001 - every refusal is shown to the visitor beside what caused it
            return json_payload({"detail": refusal(err)}, status=400)
