"""AEGIS Sentinel - Complaints Registry Page View."""

from typing import Dict, Any
from ui.pages.base_page import BasePage


class ComplaintsPage(BasePage):
    """Complaints Registry & Public Disclosure Intake view."""

    def __init__(self, nav_data: Dict[str, Any], parent=None):
        super().__init__(nav_data, parent)
