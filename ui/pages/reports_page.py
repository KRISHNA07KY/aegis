"""AEGIS Sentinel - Reports & Briefings Page View."""

from typing import Dict, Any
from ui.pages.live_data_page import LiveDataPage


class ReportsPage(LiveDataPage):
    """Intelligence Briefing & ReportLab PDF Export view."""

    source = "messages"
    panel_title = "Communication intelligence available for reporting"
