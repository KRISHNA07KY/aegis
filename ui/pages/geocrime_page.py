"""AEGIS Sentinel - GeoCrime Spatial Map Page View."""

from typing import Dict, Any
from ui.pages.base_page import BasePage


class GeoCrimePage(BasePage):
    """Geospatial Risk Mapping & Crime Hotspot view."""

    def __init__(self, nav_data: Dict[str, Any], parent=None):
        super().__init__(nav_data, parent)
