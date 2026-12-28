import pytest
from playwright.sync_api import expect

from .helpers import (
    assert_contract,
    assert_reconciled,
    auth,
    counts,
    order_rows,
    post_order,
)

pytestmark = pytest.mark.ui


@pytest.mark.requirement("UI-01", "ORD-01", "CAN-01", "DB-01")
def test_user_reserves_and_cancels_browser_api_database(target, page):
    page.goto(target.url)
    product = page.get_by_label("Product")
    expect(product.locator("option")).to_have_count(2)
    product.select_option("HEADPHONES")
    page.get_by_label("Quantity").fill("2")

    with page.expect_response(
        lambda r: r.url.endswith("/api/orders") and r.request.method == "POST"
    ) as captured:
        page.get_by_role("button", name="Reserve").click()
    assert captured.value.status == 201
    order = captured.value.json()
    expect(page.get_by_role("status")).to_have_text("Reservation confirmed")
    expect(page.get_by_text("reserved", exact=True)).to_be_visible()
    expect(page.get_by_text("$259.98", exact=True)).to_be_visible()
    expect(page.get_by_text(order["id"], exact=True)).to_be_visible()
    expect(product.locator('option[value="HEADPHONES"]')).to_have_text(
        "Headphones (6 available)"
    )

    detail = target.request("GET", f"/api/orders/{order['id']}", headers=auth())
    assert assert_contract(detail, "getOrder", 200) == order
    assert counts(target)["HEADPHONES"] == 6
    assert order_rows(target) == [("alice", "HEADPHONES", 2, "reserved")]

    with page.expect_response(lambda r: r.url.endswith("/cancel")) as cancellation:
        page.get_by_role("button", name="Cancel reservation").click()
    assert cancellation.value.status == 200
    expect(page.get_by_role("status")).to_have_text("Reservation cancelled")
    expect(page.get_by_text("cancelled", exact=True)).to_be_visible()
    expect(product.locator('option[value="HEADPHONES"]')).to_have_text(
        "Headphones (8 available)"
    )
    expect(page.get_by_role("button", name="Cancel reservation")).to_be_hidden()
    assert_reconciled(target)
    assert counts(target)["HEADPHONES"] == 8


@pytest.mark.requirement("UI-02", "CON-01")
def test_stale_stock_rejection_is_not_false_success(target, page):
    page.goto(target.url)
    product = page.get_by_label("Product")
    expect(product.locator('option[value="CABLE"]')).to_have_text(
        "USB cable (1 available)"
    )
    product.select_option("CABLE")
    # Another user purchases the final unit after the browser displays stock.
    assert_contract(
        post_order(target, "other-client", "CABLE", owner="bob"), "createOrder", 201
    )
    with page.expect_response(
        lambda r: r.url.endswith("/api/orders") and r.request.method == "POST"
    ) as captured:
        page.get_by_role("button", name="Reserve").click()
    assert captured.value.status == 409
    expect(page.get_by_role("alert")).to_have_text("Insufficient stock.")
    expect(page.get_by_role("status")).to_be_empty()
    expect(product.locator('option[value="CABLE"]')).to_have_text(
        "USB cable (0 available)"
    )
    expect(page.get_by_text("Reservation confirmed")).to_be_hidden()
    assert order_rows(target) == [("bob", "CABLE", 1, "reserved")]
    assert_reconciled(target)


@pytest.mark.requirement("UI-01", "VAL-01")
def test_browser_required_quantity_and_keyboard_submission(target, page):
    page.goto(target.url)
    expect(page.get_by_label("Product").locator("option")).to_have_count(2)
    quantity = page.get_by_label("Quantity")
    quantity.fill("0")
    page.get_by_role("button", name="Reserve").click()
    assert quantity.evaluate("(el) => el.validity.rangeUnderflow")
    assert order_rows(target) == []
    quantity.fill("1")
    # Submit using keyboard rather than relying on pointer-specific navigation.
    quantity.press("Enter")
    expect(page.get_by_role("status")).to_have_text("Reservation confirmed")
    assert len(order_rows(target)) == 1
    assert_reconciled(target)
