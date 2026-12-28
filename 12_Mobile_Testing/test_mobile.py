"""Responsive layout, touch interactions and known target-size issue checks."""

import pytest
from playwright.sync_api import expect

from conftest import DATA

# Usability target; not a WCAG AA conformance claim.
MIN_TOUCH = 44


class KnownTouchTargetViolation(AssertionError):
    """Only an observed target-size violation may be expected to fail."""


def _no_horizontal_scroll(page) -> bool:
    return page.evaluate(
        "() => document.documentElement.scrollWidth <= window.innerWidth"
    )


@pytest.mark.mobile
def test_no_horizontal_scroll(mobile_page):
    page, profile = mobile_page
    assert _no_horizontal_scroll(page), f"Horizontal overflow on {profile['name']}"


@pytest.mark.mobile
def test_add_to_cart_by_tap(mobile_page):
    page, _ = mobile_page
    page.locator(".inventory_item").first.get_by_role(
        "button", name="Add to cart"
    ).tap()
    expect(page.locator(".shopping_cart_badge")).to_have_text("1")


@pytest.mark.mobile
def test_product_name_and_button_do_not_overlap(mobile_page):
    """Regression check used to disprove BUG-007."""
    page, _ = mobile_page
    boxes = page.evaluate(
        """() => {
            const item = document.querySelector('.inventory_item');
            const name = item.querySelector('.inventory_item_name').getBoundingClientRect();
            const btn = item.querySelector('button').getBoundingClientRect();
            return {
                vertical: Math.min(name.bottom, btn.bottom) - Math.max(name.top, btn.top),
                horizontal: Math.min(name.right, btn.right) - Math.max(name.left, btn.left)
            };
        }"""
    )
    assert (
        boxes["vertical"] <= 0 or boxes["horizontal"] <= 0
    ), f"Button overlaps product name: {boxes}"


@pytest.mark.mobile
@pytest.mark.known_bug
@pytest.mark.xfail(
    strict=True,
    raises=KnownTouchTargetViolation,
    reason="BUG-010: Add to cart button measured 34 px high",
)
def test_add_to_cart_touch_target_is_large_enough(mobile_page):
    page, _ = mobile_page
    size = page.evaluate(
        """() => {
            const btn = document.querySelector('.inventory_item button');
            const r = btn.getBoundingClientRect();
            return { w: Math.round(r.width), h: Math.round(r.height) };
        }"""
    )
    if size["h"] < MIN_TOUCH:
        raise KnownTouchTargetViolation(
            f"Touch target height {size['h']}px < {MIN_TOUCH}px"
        )


@pytest.mark.mobile
@pytest.mark.known_bug
@pytest.mark.xfail(
    strict=True,
    raises=KnownTouchTargetViolation,
    reason="BUG-010: Open Menu measured 20x20 px",
)
def test_menu_button_touch_target(mobile_page):
    page, _ = mobile_page
    size = page.evaluate(
        """() => {
            const btn = document.querySelector('#react-burger-menu-btn');
            const r = btn.getBoundingClientRect();
            return { w: Math.round(r.width), h: Math.round(r.height) };
        }"""
    )
    if size["w"] < MIN_TOUCH or size["h"] < MIN_TOUCH:
        raise KnownTouchTargetViolation(f"Menu button too small: {size}")


@pytest.mark.mobile
@pytest.mark.known_bug
@pytest.mark.xfail(
    strict=True,
    raises=KnownTouchTargetViolation,
    reason="BUG-010: sidebar items measured 41 px high",
)
def test_sidebar_links_touch_target(mobile_page):
    page, _ = mobile_page
    page.locator("#react-burger-menu-btn").tap()
    heights = page.evaluate(
        """() => [...document.querySelectorAll('.bm-item')]
            .map(el => Math.round(el.getBoundingClientRect().height))
            .filter(h => h > 0)"""
    )
    assert heights, "No visible sidebar links to measure"
    if any(height < MIN_TOUCH for height in heights):
        raise KnownTouchTargetViolation(f"Menu item heights: {heights}")


@pytest.mark.mobile
def test_orientation_change(mobile_page):
    page, profile = mobile_page
    landscape = profile["landscape"]
    page.set_viewport_size(landscape)
    assert _no_horizontal_scroll(
        page
    ), f"Horizontal overflow in landscape on {profile['name']}"


@pytest.mark.mobile
def test_checkout_flow_on_mobile(mobile_page):
    page, _ = mobile_page
    page.locator(".inventory_item").first.get_by_role(
        "button", name="Add to cart"
    ).tap()
    page.locator(".shopping_cart_link").tap()
    page.locator('[data-test="checkout"]').tap()
    page.locator('[data-test="firstName"]').fill("Ivan")
    page.locator('[data-test="lastName"]').fill("Petrov")
    page.locator('[data-test="postalCode"]').fill(DATA["postal_codes"][0])
    page.locator('[data-test="continue"]').tap()
    page.locator('[data-test="finish"]').tap()
    expect(page.locator(".complete-header")).to_have_text("Thank you for your order!")
