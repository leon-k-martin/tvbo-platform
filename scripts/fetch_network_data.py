"""Add the data files of tvbo's library networks that its package on PyPI leaves out for their size.

A network of the library is a YAML record beside an HDF5 file with its matrices, which ``data_file`` names. The package holds every record and only some of the files, and without its file a network can be neither drawn nor written as code. This fetches each missing one from tvbo's repository at the tag of the installed version, so record and data belong together, and exits with an error when one cannot be had.
"""

import re
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
from importlib.util import find_spec
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry

SOURCE = f"https://raw.githubusercontent.com/virtual-twin/tvbo/v{version('tvbo')}/tvbo/explore/database/networks/"


def fetch(file: Path) -> None:
    """Download *file*, one of the library, asking again with growing pauses while GitHub is too busy to answer."""
    with requests.Session() as session:
        session.mount(SOURCE, HTTPAdapter(max_retries=Retry(6, backoff_factor=2, status_forcelist=(429, 500, 502, 503, 504))))
        answer = session.get(SOURCE + file.name, timeout=120)
    answer.raise_for_status()
    file.write_bytes(answer.content)


if __name__ == "__main__":
    networks = Path(find_spec("tvbo.explore.database").submodule_search_locations[0]) / "networks"
    named = {networks / name for record in networks.glob("*.yaml") for name in re.findall(r"^data_file:\s*['\"]?([\w.-]+\.h5)", record.read_text(encoding="utf-8"), re.MULTILINE)}
    missing = [file for file in named if not file.exists()]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(fetch, missing))
    print(f"{len(missing)} of {len(named)} network data files fetched")
