"""Fail the image build when the installed tvbo lacks a module or name the addons import.

The image follows the newest tvbo release, and the addons import tvbo inside functions, so a release that moves or removes something they use (tvbo 0.9.2 removed ``tvbo.utils.pydantic_loader``) would otherwise only show at run time, as a skipped ingest or an endpoint error. This reads every ``import tvbo…`` and ``from tvbo… import …`` in the addons' Python files, performs each one, and exits non-zero naming every one that fails.

Usage: ``python3 check_tvbo_imports.py <addons folder>``
"""

import ast
import importlib
import sys
from pathlib import Path


def tvbo_imports(folder: Path) -> set[tuple[str, str | None]]:
    """Every ``(module, name)`` the Python files under *folder* import from tvbo; *name* is ``None`` for a plain ``import``."""
    found = set()
    for path in folder.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"), str(path))):
            if isinstance(node, ast.Import):
                found |= {(alias.name, None) for alias in node.names if alias.name.split(".")[0] == "tvbo"}
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and (node.module or "").split(".")[0] == "tvbo":
                found |= {(node.module, alias.name) for alias in node.names}
    return found


def missing(imports: set[tuple[str, str | None]]) -> list[str]:
    """The imports that fail against the installed tvbo, as the statement a reader would write."""
    failed = []
    for module, name in sorted(imports, key=lambda item: (item[0], item[1] or "")):
        try:
            loaded = importlib.import_module(module)
            if name is not None and not hasattr(loaded, name):
                importlib.import_module(f"{module}.{name}")
        except Exception as exc:  # noqa: BLE001
            failed.append(f"{'import ' + module if name is None else f'from {module} import {name}'}: {type(exc).__name__}: {exc}")
    return failed


if __name__ == "__main__":
    imports = tvbo_imports(Path(sys.argv[1]))
    failed = missing(imports)
    for line in failed:
        print(f"✗ {line}", file=sys.stderr)
    print(f"{len(imports) - len(failed)}/{len(imports)} tvbo imports of the addons resolve")
    sys.exit(1 if failed else 0)
