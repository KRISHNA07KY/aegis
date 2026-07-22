"""AEGIS Sentinel - Fraud Network Intelligence Page View."""

from typing import Dict, Any
from ui.pages.live_data_page import LiveDataPage


class FraudNetworkPage(LiveDataPage):
    """Fraud Syndicate & Graph Network Intelligence view."""

    source = "transactions"
    panel_title = "Transaction links available for network analysis"
