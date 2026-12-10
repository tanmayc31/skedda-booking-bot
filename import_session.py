"""
Load a login exported by save_session.py into this machine's browser profile.
Used on the VM, where there's no screen to log in on.

Usage (after copying session_data_<account>/state.json to the VM):
    python import_session.py friend   # state.json -> session_data_friend/ profile
"""

import json
import os
import sys
from playwright.sync_api import sync_playwright

ACCOUNT = sys.argv[1] if len(sys.argv) > 1 else None
SESSION_DIR = f"session_data_{ACCOUNT}" if ACCOUNT else "session_data"
STATE_FILE = os.path.join(SESSION_DIR, "state.json")
BOOKING_URL = "https://nustudyspaces.skedda.com/booking?viewmapid=c8da574c60ce457b8a760bb2a4e7ce37&viewtype=0"

with open(STATE_FILE) as f:
    cookies = json.load(f)["cookies"]

with sync_playwright() as p:
    context = p.chromium.launch_persistent_context(user_data_dir=SESSION_DIR, headless=True)
    context.add_cookies(cookies)
    page = context.new_page()
    page.goto(BOOKING_URL, wait_until="domcontentloaded", timeout=45000)
    try:
        page.wait_for_selector('button[title="Make a new booking"]', timeout=30000)
        print(f"✅ Logged in — session imported into {SESSION_DIR}/")
    except Exception:
        print(f"❌ Not logged in after import (ended at {page.url})")
    context.close()
