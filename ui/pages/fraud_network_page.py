"""AEGIS Sentinel - Fraud Network Intelligence Page View."""

from typing import Dict, Any
from ui.pages.base_page import BasePage


class FraudNetworkPage(BasePage):
    """Fraud Syndicate & Graph Network Intelligence view."""

    def __init__(self, nav_data: Dict[str, Any], parent=None):
        super().__init__(nav_data, parent)
