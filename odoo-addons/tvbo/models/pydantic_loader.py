"""Validate TVBO records as the platform stores and receives them against tvbo's generated Pydantic models.

tvbo's models read its YAML dialect themselves (keyed collections, aliases, the file envelope). What this module adds is the shape Odoo gives a record: a scalar list stored as one newline-separated text, a many2many or many2one returned as whole objects where the schema holds an identifier, and platform-only fields such as ``visibility`` or ``owner`` beside the schema's slots. :func:`validate` folds that shape back and, with ``drop_unknown``, drops what the schema does not declare; anything else still rejects unknown keys. Curated files and YAML output go through tvbo directly (``tvbo.specify.sources.yaml_loader.load``, ``tvbo.specify.records.to_yaml``).
"""

from __future__ import annotations

import copy
import re
from typing import Any, Union, get_args, get_origin

import yaml
from pydantic import BaseModel
from tvbo.specify.datamodel import dialect
from tvbo.specify.datamodel import pydantic as datamodel
from tvbo.specify.sources import yaml_loader


def model(name: str) -> type[BaseModel]:
    """The generated Pydantic class called *name* (``"SimulationExperiment"``, ``"Dynamics"``, …)."""
    cls = getattr(datamodel, name, None)
    if not (isinstance(cls, type) and issubclass(cls, BaseModel)):
        raise ValueError(f"Unknown TVBO datamodel class: {name!r}")
    return cls


def _candidates(annotation: Any):
    """The concrete types an annotation allows, with ``Optional`` and ``Union`` unwrapped."""
    if get_origin(annotation) is Union:
        for arg in get_args(annotation):
            if arg is not type(None):
                yield from _candidates(arg)
    else:
        yield annotation


def _first_model(annotation: Any) -> type[BaseModel] | None:
    """The first Pydantic model among the types *annotation* allows, if any."""
    for cand in _candidates(annotation):
        if isinstance(cand, type) and issubclass(cand, BaseModel):
            return cand
    return None


def _split_text_blobs(model_cls: type[BaseModel], data: dict) -> None:
    """Split each scalar-list slot Odoo stored as a newline- or bullet-separated text into the list it states, before the dialect reads the text as the list's one member."""
    for fname, info in model_cls.model_fields.items():
        if not isinstance(data.get(fname), str):
            continue
        for cand in _candidates(info.annotation):
            args = get_args(cand)
            if get_origin(cand) in (list, tuple, set) and not (args and _first_model(args[0])):
                parts = [re.sub(r"^[-*]\s*", "", p.strip()) for p in re.split(r"[\r\n]+", data[fname])]
                data[fname] = [p for p in parts if p]
                break


def _fold(model_cls: type[BaseModel], data: Any, drop_unknown: bool) -> Any:
    """Fold *data* in place into the dialect *model_cls* validates: scalar-list texts split, tvbo's dialect applied (aliases and collection keys, so an aliased slot is known by its canonical name before anything is dropped), with *drop_unknown* the undeclared keys removed, and objects Odoo returns for identifier slots collapsed to that identifier, recursively."""
    if not isinstance(data, dict):
        return data
    _split_text_blobs(model_cls, data)
    dialect.normalize(model_cls.__name__, data)
    if drop_unknown:
        for key in [key for key in data if key not in model_cls.model_fields]:
            del data[key]
    for fname, info in model_cls.model_fields.items():
        if fname not in data:
            continue
        value = data[fname]
        for cand in _candidates(info.annotation):
            origin, args = get_origin(cand), get_args(cand)
            if origin is dict and isinstance(value, (dict, list)) and len(args) == 2 and (member_cls := _first_model(args[1])):
                for member in value.values() if isinstance(value, dict) else value:
                    _fold(member_cls, member, drop_unknown)
                break
            if origin in (list, tuple, set) and isinstance(value, list):
                member_cls = _first_model(args[0]) if args else None
                if member_cls:
                    for member in value:
                        _fold(member_cls, member, drop_unknown)
                else:
                    data[fname] = [(m.get("name") or m.get("id")) if isinstance(m, dict) else m for m in value]
                break
            if isinstance(cand, type) and issubclass(cand, BaseModel) and isinstance(value, dict):
                _fold(cand, value, drop_unknown)
                break
            if cand is str and isinstance(value, dict):
                data[fname] = value.get("name") or value.get("id")
                break
    return data


def validate(data: dict, class_name: str, *, drop_unknown: bool = False) -> BaseModel:
    """The record *data* states, as an instance of the class called *class_name*. With ``drop_unknown`` the keys the schema does not declare are dropped instead of rejected."""
    target = model(class_name)
    return yaml_loader.construct(_fold(target, copy.deepcopy(data), drop_unknown), target)


def loads(text: str, class_name: str) -> BaseModel:
    """The record the YAML *text* states. The text comes from users, so it is parsed with PyYAML's safe loader: ``<<:`` merge keys work, while ``!include`` and text that names a file are refused, so a request can never make the server read its own files."""
    data = yaml.load(text, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader)) or {}
    if not isinstance(data, dict):
        raise ValueError("The YAML must state one record as a mapping of its fields.")
    return validate(yaml_loader.load_as_dict(data), class_name)
