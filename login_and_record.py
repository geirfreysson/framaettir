"""Open a visible browser so the user can log in to Íslendingabók.

As soon as login succeeds, the session (including session cookies) is saved to
auth.json and a few sample pages are fetched into capture/ for inspection.
The window then closes by itself.
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent
CAPTURE = ROOT / "capture"
CAPTURE.mkdir(exist_ok=True)
BASE = "https://islendingabok.is"
SAMPLES = {
    "horizontal": f"{BASE}/tree-horizontal?indId=240585",
    "individual": f"{BASE}/individual?indId=3246976",
}

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    ctx = browser.new_context()
    page = ctx.new_page()
    page.goto(f"{BASE}/login")
    # Wait (up to 10 min) until the user has logged in and left the login page.
    page.wait_for_url(lambda url: "/login" not in url and "/api/login" not in url, timeout=600_000)
    page.wait_for_load_state("networkidle")
    ctx.storage_state(path=str(ROOT / "auth.json"))
    print("Logged in, session saved")
    for name, url in SAMPLES.items():
        page.goto(url)
        page.wait_for_load_state("networkidle")
        (CAPTURE / f"{name}.html").write_text(page.content())
        print(name, page.url)
    browser.close()
