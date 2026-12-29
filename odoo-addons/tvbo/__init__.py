"""The TVBO platform. tvbo is imported here with the process-wide `logging.disable` level kept as it was, since a tvbo that disables logging on import would silence Odoo's server log and the test runner."""
import logging as _logging

_prev_disable = _logging.root.manager.disable
import tvbo  # noqa: F401,E402
_logging.disable(_prev_disable)

from . import models  # noqa: E402
from . import controllers  # noqa: E402

from .models.ingest import post_init_hook  # noqa: F401,E402  (referenced by __manifest__)
