"""Fetch a few pages with the saved login, for inspecting structure."""
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent
with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(str(ROOT / "chrome-profile"), headless=True)
    page = ctx.new_page()
    for name, url in [
        ("horizontal", "https://islendingabok.is/tree-horizontal?indId=240585"),
        ("individual", "https://islendingabok.is/individual?indId=3246976"),
    ]:
        page.goto(url)
        page.wait_for_load_state("networkidle")
        (ROOT / "capture" / f"{name}.html").write_text(page.content())
        print(name, page.url)
    ctx.close()
