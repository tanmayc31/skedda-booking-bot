"""
Save a Skedda login session (one-time SSO + Duo).

Usage:
    python save_session.py            # your account  -> session_data/
    python save_session.py friend     # second account -> session_data_friend/

Also exports the cookies to <session dir>/state.json so the login can be
copied to the VM and loaded there with import_session.py.
"""

import os
import sys
from playwright.sync_api import sync_playwright

ACCOUNT = sys.argv[1] if len(sys.argv) > 1 else None
SESSION_DIR = f"session_data_{ACCOUNT}" if ACCOUNT else "session_data"
STATE_FILE = os.path.join(SESSION_DIR, "state.json")
BOOKING_URL = "https://nustudyspaces.skedda.com/booking?viewmapid=c8da574c60ce457b8a760bb2a4e7ce37"

os.makedirs(SESSION_DIR, exist_ok=True)

print("=" * 55)
print(f"  SKEDDA SESSION SETUP — {SESSION_DIR}")
print("=" * 55)
print("Complete login in the browser (5 min timeout).")
print("=" * 55)

with sync_playwright() as p:
    context = p.chromium.launch_persistent_context(
        user_data_dir=SESSION_DIR,
        headless=False,
        args=["--start-maximized", "--no-sandbox"],
    )
    page = context.new_page()
    page.goto(BOOKING_URL, wait_until="domcontentloaded", timeout=120000)

    print("\nWaiting for login... approve Duo push on your phone!")
    try:
        page.wait_for_selector('button[title="Make a new booking"]', timeout=300000)
        print("\n✅ Login successful! Saving session...")
        context.storage_state(path=STATE_FILE)
        context.close()
        print(f"✅ Session saved to {SESSION_DIR}/ (cookies exported to {STATE_FILE})")
    except Exception as e:
        print(f"❌ Timed out: {e}")
        context.close()
