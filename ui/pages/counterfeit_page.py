"""AEGIS Sentinel - Counterfeit & OCR Vision Page View."""

from typing import Dict, Any
from ui.pages.live_data_page import LiveDataPage


class CounterfeitPage(LiveDataPage):
    """Document Forensics & OpenCV OCR Vision view."""

    source = "currency_images"
    panel_title = "Imported document and currency evidence"
