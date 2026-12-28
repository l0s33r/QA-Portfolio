"""Mobile device emulation fixtures with isolated browser contexts."""

import json
import os
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

DATA = json.loads(
    (Path(__file__).parent / "artifacts" / "mobile-test-data.json").read_text(
        encoding="utf-8"
    )
)
PHONE_PROFILES = [
    profile for profile in DATA["profiles"] if profile["id"] != "ipad-mini"
]


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as playwright:
        instance = playwright.chromium.launch(headless=True)
        yield instance
        instance.close()


@pytest.fixture(
    params=PHONE_PROFILES, ids=[profile["id"] for profile in PHONE_PROFILES]
)
def mobile_page(browser, request):
    """Fresh mobile context for each profile."""
    profile = request.param
    context = browser.new_context(
        viewport=profile["viewport"],
        device_scale_factor=profile["dpr"],
        is_mobile=True,
        has_touch=True,
        user_agent=profile["ua"],
        locale=DATA["locales"][0],
    )
    page = context.new_page()
    page.goto(os.getenv("SAUCE_BASE_URL", "https://www.saucedemo.com/"))
    page.locator('[data-test="username"]').fill(
        os.getenv("SAUCE_STANDARD_USER", "standard_user")
    )
    page.locator('[data-test="password"]').fill(
        os.getenv("SAUCE_PASSWORD", "secret_sauce")
    )
    page.locator('[data-test="login-button"]').tap()
    page.locator(".inventory_item").first.wait_for()
    yield page, profile
    context.close()
