"""Session browser and isolated per-test contexts for Playwright."""

import pytest
from playwright.sync_api import sync_playwright

from config import PASSWORD, STANDARD_USER, VIEWPORT
from pages.login_page import LoginPage


@pytest.fixture(scope="session")
def browser():
    """Reuse one browser per test session."""
    with sync_playwright() as playwright:
        instance = playwright.chromium.launch(headless=True)
        yield instance
        instance.close()


@pytest.fixture
def page(browser):
    """Create a fresh isolated context per test."""
    context = browser.new_context(viewport=VIEWPORT)
    page = context.new_page()
    yield page
    context.close()


@pytest.fixture
def login_page(page):
    """Login page."""
    return LoginPage(page)


@pytest.fixture
def logged_in_page(page):
    """Page authenticated as the standard fixture user."""
    LoginPage(page).open().login(STANDARD_USER, PASSWORD)
    return page
