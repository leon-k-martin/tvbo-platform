"""What tvbo would do on the server for a record a user wrote. tvbo imports and calls a function a record names and runs the Python it holds, and up to 0.10.0 it also runs an equation that is Python. So the server writes code only with a tvbo that refuses such equations, and settles or runs only a record that names no code and no file of its own."""
from pathlib import Path

import tvbo

TVBO = Path(tvbo.__file__).resolve().parent
"""tvbo's own folder, the only one a record may name a file in."""
CODE_SLOTS = frozenset({"module", "source_code", "pycode"})
"""The slots under which a tvbo record holds code of its own: the module of a function or a class tvbo imports and calls (its `builder`, `callable`, `loader` or `class_reference`), or Python it runs."""
FILE_SLOTS = frozenset("path source bids_dir bids_root data_file dataLocation mesh_file members_file subjects_file phenotype_file".split())
"""The slots under which a tvbo record names a file or a folder for tvbo to read."""


def refuses_code_in_records():
    """Whether the installed tvbo refuses a record whose text would act in the code written from it. An older tvbo runs an equation that is Python."""
    from tvbo import export

    return hasattr(export, "refuse_code_in_record")


def _outside_tvbo(value):
    """Whether the file *value* names lies outside tvbo's folder: an absolute path that leads elsewhere, one from a home folder, or a relative one that climbs out of its folder."""
    path = Path(value)
    if path.is_absolute():
        return not path.resolve().is_relative_to(TVBO)
    return value.startswith("~") or ".." in path.parts


def own_code(spec, path=()):
    """The place where *spec*, a record as plain data, first holds code of its own (``CODE_SLOTS``) or names a file outside tvbo's folder (``FILE_SLOTS``), as ``network/graph_generator/builder/module``; None where it does neither."""
    items = spec.items() if isinstance(spec, dict) else enumerate(spec) if isinstance(spec, list) else ()
    for key, value in items:
        here = (*path, key)
        if value and (key in CODE_SLOTS or key in FILE_SLOTS and isinstance(value, str) and _outside_tvbo(value)):
            return "/".join(map(str, here))
        if found := own_code(value, here):
            return found
    return None
