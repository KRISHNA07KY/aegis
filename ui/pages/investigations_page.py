"""AEGIS Sentinel - Investigations Page View."""

from typing import Dict, Any
from ui.pages.base_page import BasePage


class InvestigationsPage(BasePage):
    """Investigations & Case Lifecycle Management view."""

    def __init__(self, nav_data: Dict[str, Any], parent=None):
        super().__init__(nav_data, parent)
