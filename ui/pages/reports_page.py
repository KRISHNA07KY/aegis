"""AEGIS Sentinel - Reports & Briefings Page View."""

from typing import Dict, Any
from ui.pages.base_page import BasePage


class ReportsPage(BasePage):
    """Intelligence Briefing & ReportLab PDF Export view."""

    def __init__(self, nav_data: Dict[str, Any], parent=None):
        super().__init__(nav_data, parent)
