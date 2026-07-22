"""AEGIS Sentinel - Money Mule Detection Page View."""

from typing import Dict, Any
from ui.pages.live_data_page import LiveDataPage


class MoneyMulePage(LiveDataPage):
    """Money Mule & Illicit Flow Analytics view."""

    source = "transactions"
    panel_title = "Financial transactions for mule-flow triage"
