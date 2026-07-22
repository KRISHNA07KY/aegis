"""AEGIS Sentinel - GeoCrime Spatial Map Page View."""

from typing import Dict, Any
from ui.pages.live_data_page import LiveDataPage


class GeoCrimePage(LiveDataPage):
    """Geospatial Risk Mapping & Crime Hotspot view."""

    source = "crime_locations"
    panel_title = "Crime locations and hotspot inputs"
