# -*- coding: utf-8 -*-
"""The Experiment Builder: the shared TVBO editor (the ``tvbo-ui`` package) as a page of the platform.

The page, its bundle and the calls it makes come from the installed ``tvbo_ui``. The calls are those of ``tvbo_ui.public``, the host for a server that strangers reach: they read the schema and the curated records, answer everything about the visitor's experiment from a limited process of its own, and never run it. Saving to an account is the platform's own.
"""
import json
import logging
from ipaddress import ip_address, ip_network
from urllib.parse import urlencode

import psycopg2
from odoo import http
from odoo.http import request
from tvbo_ui import STATIC, apart, public
from tvbo_ui.host import refusal

from ..models import pydantic_loader
from ..models.model_sharing import NameTaken
from .assets import json_payload, static_response

_logger = logging.getLogger(__name__)


def capabilities():
    """What the editor can do here: what ``tvbo_ui.public`` offers, and ``push``, which saves to the account of whoever is signed in."""
    return public.capabilities() + ([] if request.env.user._is_public() else ["push"])


def push(spec, visibility, cls="SimulationExperiment", known=None):
    """Save *spec*, a record of the schema class *cls*, to the user's account (``ModelShare.save_element``), and with the *visibility* ``shared`` submit it for review. Answers with its ``id``, the ``url`` of its page and a ``message`` where the submission has something to say. The user's element whose id the editor gives as *known*, since it was opened or saved there, is replaced, also under a new name; another one that has the name already is named under ``taken`` and nothing is saved."""
    if request.env.user._is_public():
        raise ValueError("Log in to save to your account.")
    record = pydantic_loader.validate(spec, cls)
    try:
        share = request.env["tvbo.model_share"].sudo().save_element(record, known)
    except NameTaken as taken:
        other = taken.share
        return {"taken": {"id": other.target.id, "url": other.page_url(), "published": other.publication_state == "published"}}
    outcome = share.submit_for_review() if visibility == "shared" else {}
    failed = [check["detail"] for check in outcome.get("report", {}).get("checks", []) if not check["ok"]]
    return {"id": share.target.id, "url": share.page_url(), "message": " ".join([outcome.get("message", ""), *failed]).strip()}


KNOWN = {"experiment": ("tvbo.simulation_experiment", "SimulationExperiment"), "dynamics": ("tvbo.dynamics", "Dynamics")}
"""The model and the class of what the editor saves, by its name in the address of the page, in the order the page looks for them."""

METHODS = {**public.METHODS, "capabilities": capabilities, "push": push}


def asker():
    """Who a computation is for, as ``apart.asked_by`` counts it: the account, or without one the address the request comes from, as the proxy in front of the server gives it. The IPv6 addresses of one connection, which share their first 64 bits, are one."""
    if not request.env.user._is_public():
        return apart.asked_by(f"user {request.env.uid}", member=True)
    address = request.httprequest.headers.get("X-Forwarded-For", "").split(",")[-1].strip() or request.httprequest.remote_addr
    return apart.asked_by(connection(address))


def connection(address):
    """What tells one connection from another in *address*; text that is no address stands for itself."""
    try:
        parsed = ip_address(address)
    except ValueError:
        return address
    if parsed.version == 4:
        return address
    return str(parsed.ipv4_mapped or ip_network((parsed, 64), strict=False))


def known_element(query):
    """The user's own element that the address opens, by its class, as the editor's Share column keeps it: saving updates this one. Empty for anything else."""
    name = next((name for name in KNOWN if query.get(name)), None)
    if not name:
        return {}
    model, cls = KNOWN[name]
    share = request.env["tvbo.model_share"].sudo().owned(model).filtered(lambda share: str(share.target.id) == query[name])
    return {cls: {"id": share.target.id, "url": share.page_url(), "name": share.target[share.target._rec_name] or "", "published": share.publication_state == "published"}} if share else {}


def bundle_version(name):
    """What a page puts behind the address of a bundle of ``tvbo_ui``, so a browser loads a new build once."""
    return int((STATIC / name).stat().st_mtime)


class EditorController(http.Controller):

    @http.route("/tvbo/configurator", type="http", auth="public", methods=["GET"], website=True)
    def page(self, **kw):
        """The editor. ``?experiment=<id>`` opens that record, ``?dynamics=<id>`` and the like start a new experiment from it. The process that computes for the editor starts with the page, since loading tvbo takes a while."""
        apart.start()
        login = "/web/login?" + urlencode({"redirect": request.httprequest.full_path.rstrip("?")}) if request.env.user._is_public() else None
        return request.render("tvbo.editor_page", {"login": login, "keep": f"tvbo-ui.session.{request.env.uid}", "known": json.dumps(known_element(kw)), "version": bundle_version("index.js")})

    @http.route("/tvbo/ui/static/<path:path>", type="http", auth="none", methods=["GET"], csrf=False)
    def static(self, path, **kw):
        return static_response(str(STATIC), path)

    @http.route("/tvbo/ui/<string:method>", type="http", auth="public", methods=["POST"], csrf=False)
    def call(self, method, **kw):
        """One call of the editor's host interface, its parameters as a JSON body, which no form of another site can send; a refused call answers 400 with the reason in ``detail``."""
        if method not in METHODS:
            return json_payload({"detail": f"no such method: {method}"}, status=404)
        try:
            with asker(), request.env.cr.savepoint():
                return json_payload(METHODS[method](**request.httprequest.get_json()))
        except psycopg2.OperationalError:
            raise  # Odoo tries the request again
        except psycopg2.Error:
            _logger.exception("The editor's call %s failed in the database", method)
            return json_payload({"detail": "The platform could not store this. Nothing was changed."}, status=400)
        except Exception as err:  # noqa: BLE001 - every refusal is shown to the visitor beside what caused it
            return json_payload({"detail": refusal(err)}, status=400)
