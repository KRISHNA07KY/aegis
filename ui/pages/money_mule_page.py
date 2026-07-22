"""AEGIS Sentinel - Money Mule Detection Page View."""

from typing import Dict, Any
from ui.pages.base_page import BasePage


class MoneyMulePage(BasePage):
    """Money Mule & Illicit Flow Analytics view."""

    def __init__(self, nav_data: Dict[str, Any], parent=None):
        super().__init__(nav_data, parent)
