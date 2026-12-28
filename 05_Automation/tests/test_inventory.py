"""Catalog smoke and sorting tests."""

import pytest
from playwright.sync_api import expect

from pages.inventory_page import InventoryPage


@pytest.mark.smoke
def test_inventory_loads(logged_in_page):
    inventory = InventoryPage(logged_in_page)
    expect(inventory.title).to_have_text("Products")
    assert len(inventory.names_list()) == 6


@pytest.mark.smoke
def test_add_to_cart_updates_badge(logged_in_page):
    inventory = InventoryPage(logged_in_page)
    inventory.add_to_cart("Sauce Labs Backpack")
    inventory.expect_cart_count(1)


@pytest.mark.regression
def test_remove_from_cart_updates_badge(logged_in_page):
    inventory = InventoryPage(logged_in_page)
    inventory.add_to_cart("Sauce Labs Backpack").remove_from_cart("Sauce Labs Backpack")
    inventory.expect_cart_count(0)


@pytest.mark.regression
def test_sort_by_price_low_to_high(logged_in_page):
    inventory = InventoryPage(logged_in_page).sort_by(InventoryPage.SORT_PRICE_ASC)
    prices = inventory.prices_as_floats()
    assert prices == sorted(prices)


@pytest.mark.regression
def test_sort_by_price_high_to_low(logged_in_page):
    inventory = InventoryPage(logged_in_page).sort_by(InventoryPage.SORT_PRICE_DESC)
    prices = inventory.prices_as_floats()
    assert prices == sorted(prices, reverse=True)


@pytest.mark.regression
def test_sort_by_name_descending(logged_in_page):
    inventory = InventoryPage(logged_in_page).sort_by(InventoryPage.SORT_NAME_DESC)
    names = inventory.names_list()
    assert names == sorted(names, reverse=True)


@pytest.mark.ui
def test_product_detail_opened_from_catalog(logged_in_page):
    inventory = InventoryPage(logged_in_page)
    inventory.open_product("Sauce Labs Backpack")
    # Hidden catalog cards remain in the detail DOM with matching
    # data-test attributes; scope to the details container.
    expect(logged_in_page.locator(".inventory_details_name")).to_have_text(
        "Sauce Labs Backpack"
    )
