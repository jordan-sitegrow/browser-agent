"""cdp_lib — module CDP partage entre projets browser-driven.

Usage dans tout projet:
    from cdp_lib import Tab, browser_utils
    with Tab.for_url("example.com") as tab:
        tab.eval("...")
"""
from .cdp import Tab, list_pages, fb_tab
from . import browser_utils

__all__ = ["Tab", "list_pages", "fb_tab", "browser_utils"]
__version__ = "0.1.0"
