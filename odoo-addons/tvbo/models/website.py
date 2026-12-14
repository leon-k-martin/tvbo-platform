import base64

from odoo import models
from odoo.tools import file_open


class Website(models.Model):
    _inherit = "website"

    def _set_tvbo_favicon(self):
        """Make the TVB-O icon these websites' favicon, which ``/favicon.ico``, the touch icon and the pages all show. ``data/website_config.xml`` calls it for the default website on every update, because Odoo never updates that website's own record from another module's data."""
        with file_open("tvbo/static/src/img/favicon.png", "rb") as icon:
            self.write({"favicon": base64.b64encode(icon.read())})
