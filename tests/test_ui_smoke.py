from urllib.request import urlopen

import pytest
from playwright.sync_api import sync_playwright


def test_storefront_ui_smoke():
    try:
        with urlopen("http://127.0.0.1:8080", timeout=1.0):
            pass
    except OSError:
        pytest.skip("NiceGUI storefront is not running")

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            page.goto(
                "http://127.0.0.1:8080",
                wait_until="domcontentloaded",
                timeout=15000,
            )
            assert page.title() == "De Lotus Cosmetics"
            assert page.locator(
                'img[alt="De Lotus Cosmetics"]'
            ).is_visible()
            page.get_by_role("button", name="Support").click()
            page.get_by_text("Contact Support").wait_for(state="visible")
            assert page.get_by_placeholder(
                "Tell us how we can help..."
            ).is_visible()
        finally:
            browser.close()
