"""Shim: re-export cdp_lib.cdp so scripts can `from cdp import Tab`.

The real module lives in ./cdp_lib (installed via `pip install -e cdp_lib`,
done automatically by setup/bootstrap.py on first run).
"""
from cdp_lib.cdp import Tab, list_pages, fb_tab, main, CDP

if __name__ == "__main__":
    main()
