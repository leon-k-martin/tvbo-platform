"""Add the data files of tvbo's library networks that its package on PyPI leaves out for their size.

A network of the library is a YAML record beside an HDF5 file with its matrices, which ``data_file`` names. The package holds every record and only some of the files, and without its file a network can be neither drawn nor written as code. This fetches each missing one from tvbo's repository at the tag of the installed version, so record and data belong together, and exits with an error when one cannot be had.
"""

import re
import shutil
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
from importlib.util import find_spec
from pathlib import Path

SOURCE = f"https://raw.githubusercontent.com/virtual-twin/tvbo/v{version('tvbo')}/tvbo/database/networks/"


def fetch(file: Path) -> None:
    """Download *file*, one of the library, under another name first, so a download that breaks off leaves nothing that looks complete."""
    part = file.with_suffix(".part")
    with urllib.request.urlopen(SOURCE + file.name, timeout=120) as answer, part.open("wb") as copy:
        shutil.copyfileobj(answer, copy)
    part.rename(file)


if __name__ == "__main__":
    networks = Path(find_spec("tvbo").submodule_search_locations[0]) / "database" / "networks"
    named = {networks / name for record in networks.glob("*.yaml") for name in re.findall(r"^data_file:\s*['\"]?([\w.-]+\.h5)", record.read_text(encoding="utf-8"), re.MULTILINE)}
    missing = [file for file in named if not file.exists()]
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(fetch, missing))
    print(f"{len(missing)} of {len(named)} network data files fetched")
