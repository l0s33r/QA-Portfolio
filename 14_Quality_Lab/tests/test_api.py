from __future__ import annotations

import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from .helpers import (
    CONTRACT,
    SEED_PRICES,
    SEED_STOCK,
    assert_contract,
    assert_reconciled,
    auth,
    counts,
    order_rows,
    post_order,
    read_rows,
)

pytestmark = pytest.mark.api


@pytest.mark.requirement("CAT-01")
def test_catalog_contract_and_seed(target):
    from jsonschema import Draft202012Validator

    for schema in CONTRACT["schemas"].values():
        Draft202012Validator.check_schema(schema)
    data = assert_contract(target.request("GET", "/api/products"), "listProducts", 200)
    assert {p["sku"]: p["stock"] for p in data["products"]} == SEED_STOCK
    assert {p["sku"]: p["price_cents"] for p in data["products"]} == SEED_PRICES


@pytest.mark.requirement("ORD-01", "DB-01")
@pytest.mark.parametrize("quantity", [1, 5], ids=["lower-bound", "upper-bound"])
def test_reservation_price_location_and_persistence(target, quantity):
    response = post_order(target, "order-1", quantity=quantity)
    document = assert_contract(response, "createOrder", 201)
    assert document == {
        "id": document["id"],
        "sku": "HEADPHONES",
        "quantity": quantity,
        "unit_price_cents": 12999,
        "total_cents": 12999 * quantity,
        "state": "reserved",
    }
    detail = target.request("GET", response.headers["Location"], headers=auth())
    assert assert_contract(detail, "getOrder", 200) == document
    assert counts(target) == {"CABLE": 1, "HEADPHONES": 8 - quantity}
    assert order_rows(target) == [("alice", "HEADPHONES", quantity, "reserved")]
    assert_reconciled(target)


@pytest.mark.requirement("ORD-01")
def test_order_keeps_price_when_catalog_changes(target):
    order = assert_contract(post_order(target, "original"), "createOrder", 201)
    # Fixture-side admin change, not a product API. SQL setup is explicit.
    with sqlite3.connect(target.database) as conn:
        conn.execute("UPDATE products SET price_cents = 9999 WHERE sku = 'HEADPHONES'")
    detail = target.request("GET", f"/api/orders/{order['id']}", headers=auth())
    assert assert_contract(detail, "getOrder", 200)["unit_price_cents"] == 12999
    new = assert_contract(post_order(target, "new-price"), "createOrder", 201)
    assert new["unit_price_cents"] == 9999


@pytest.mark.requirement("VAL-01", "DB-01")
@pytest.mark.parametrize(
    "payload",
    [
        {"sku": "HEADPHONES", "quantity": 0},
        {"sku": "HEADPHONES", "quantity": 6},
        {"sku": "HEADPHONES", "quantity": -1},
        {"sku": "HEADPHONES", "quantity": True},
        {"sku": "HEADPHONES", "quantity": 1.5},
        {"sku": "HEADPHONES", "quantity": "1"},
        {"sku": "HEADPHONES", "quantity": None},
        {"sku": "HEADPHONES"},
        {"quantity": 1},
        {"sku": "HEADPHONES", "quantity": 1, "total_cents": 1},
        {"sku": "", "quantity": 1},
        ["HEADPHONES", 1],
    ],
    ids=[
        "below-min",
        "above-max",
        "negative",
        "bool",
        "fraction",
        "string",
        "null",
        "missing-quantity",
        "missing-sku",
        "unexpected-field",
        "empty-sku",
        "array",
    ],
)
def test_invalid_order_has_no_side_effects(target, payload):
    response = target.request(
        "POST",
        "/api/orders",
        headers={**auth(), "Idempotency-Key": "validation"},
        json=payload,
    )
    error = assert_contract(response, "createOrder", 422)
    assert error["error"] == "invalid_order"
    assert counts(target) == SEED_STOCK
    assert order_rows(target) == []


@pytest.mark.requirement("VAL-01")
@pytest.mark.parametrize(
    "body,media,status,code",
    [
        ('{"sku":', "application/json", 400, "invalid_json"),
        (
            '{"sku":"CABLE","sku":"HEADPHONES","quantity":1}',
            "application/json",
            400,
            "invalid_json",
        ),
        ("", "application/json", 400, "invalid_json"),
        ("{}", "text/plain", 415, "unsupported_media_type"),
        ("x" * 4097, "application/json", 413, "body_too_large"),
    ],
    ids=["malformed", "duplicate-key", "empty-body", "wrong-media", "oversize"],
)
def test_protocol_validation(target, body, media, status, code):
    response = target.request(
        "POST",
        "/api/orders",
        data=body,
        headers={**auth(), "Content-Type": media, "Idempotency-Key": "raw"},
    )
    assert assert_contract(response, "createOrder", status)["error"] == code
    assert counts(target) == SEED_STOCK
    assert order_rows(target) == []


@pytest.mark.requirement("VAL-01")
@pytest.mark.parametrize(
    "key", [None, "", "bad key", "x" * 65], ids=["missing", "empty", "space", "long"]
)
def test_invalid_idempotency_key(target, key):
    headers = auth()
    if key is not None:
        headers["Idempotency-Key"] = key
    response = target.request(
        "POST",
        "/api/orders",
        headers=headers,
        json={"sku": "HEADPHONES", "quantity": 1},
    )
    assert assert_contract(response, "createOrder", 422)["error"] == "invalid_key"
    assert order_rows(target) == []
    assert counts(target) == SEED_STOCK


@pytest.mark.requirement("VAL-01", "DB-01")
@pytest.mark.parametrize(
    "sku,quantity,status,code",
    [
        ("UNKNOWN", 1, 404, "product_not_found"),
        ("' OR 1=1 --", 1, 404, "product_not_found"),
        ("CABLE", 2, 409, "out_of_stock"),
    ],
    ids=["missing-sku", "sql-like-sku", "insufficient-stock"],
)
def test_invalid_product_or_stock_rolls_back(target, sku, quantity, status, code):
    response = post_order(target, "reject", sku, quantity)
    assert assert_contract(response, "createOrder", status)["error"] == code
    assert counts(target) == SEED_STOCK
    assert order_rows(target) == []


@pytest.mark.requirement("AUT-01")
@pytest.mark.parametrize(
    "headers", [{}, {"Authorization": "Bearer invalid"}], ids=["missing", "invalid"]
)
def test_unauthorized_create(target, headers):
    response = target.request(
        "POST",
        "/api/orders",
        headers={**headers, "Idempotency-Key": "no-auth"},
        json={"sku": "CABLE", "quantity": 1},
    )
    assert assert_contract(response, "createOrder", 401)["error"] == "unauthorized"
    assert counts(target) == SEED_STOCK
    assert order_rows(target) == []


@pytest.mark.requirement("AUT-01", "CAN-01")
def test_object_access_is_scoped_to_owner(target):
    order = assert_contract(post_order(target, "private"), "createOrder", 201)
    path = f"/api/orders/{order['id']}"
    for method, endpoint, op in [
        ("GET", path, "getOrder"),
        ("POST", path + "/cancel", "cancelOrder"),
    ]:
        for headers, status in [(auth("bob"), 404), ({}, 401)]:
            response = target.request(method, endpoint, headers=headers)
            assert_contract(response, op, status)
    known = assert_contract(
        target.request("GET", path, headers=auth()), "getOrder", 200
    )
    assert known == order
    assert counts(target)["HEADPHONES"] == 7
    assert_reconciled(target)


@pytest.mark.requirement("IDE-01", "DB-01")
def test_replay_and_conflicting_payload(target):
    original = assert_contract(post_order(target, "replay"), "createOrder", 201)
    replay = assert_contract(post_order(target, "replay"), "createOrder", 200)
    assert replay == original
    conflict = assert_contract(
        post_order(target, "replay", quantity=2), "createOrder", 409
    )
    assert conflict["error"] == "idempotency_conflict"
    assert counts(target)["HEADPHONES"] == 7
    assert len(order_rows(target)) == 1
    # Idempotency key namespace is the authenticated identity, not global.
    other = assert_contract(
        post_order(target, "replay", owner="bob"), "createOrder", 201
    )
    assert other["id"] != original["id"]
    assert counts(target)["HEADPHONES"] == 6
    assert_reconciled(target)


def simultaneous(call):
    barrier = Barrier(2)

    def run(index):
        barrier.wait(timeout=5)
        return call(index)

    with ThreadPoolExecutor(max_workers=2) as pool:
        return list(pool.map(run, [1, 2]))


@pytest.mark.concurrency
@pytest.mark.requirement("CON-01", "DB-01")
def test_two_buyers_competing_for_last_unit(target):
    responses = simultaneous(
        lambda i: post_order(
            target, f"buyer-{i}", "CABLE", owner="alice" if i == 1 else "bob"
        )
    )
    assert sorted(r.status_code for r in responses) == [201, 409]
    for response in responses:
        body = assert_contract(response, "createOrder", response.status_code)
        if response.status_code == 409:
            assert body["error"] == "out_of_stock"
    assert counts(target)["CABLE"] == 0
    assert len(order_rows(target)) == 1
    assert_reconciled(target)


@pytest.mark.concurrency
@pytest.mark.requirement("IDE-01", "CON-01")
def test_concurrent_retries_same_key(target):
    responses = simultaneous(
        lambda _: post_order(target, "duplicate-inflight", "CABLE")
    )
    assert sorted(r.status_code for r in responses) == [200, 201]
    payloads = [assert_contract(r, "createOrder", r.status_code) for r in responses]
    assert payloads[0] == payloads[1]
    assert len(order_rows(target)) == 1
    assert counts(target)["CABLE"] == 0
    assert_reconciled(target)


@pytest.mark.requirement("CAN-01", "IDE-01", "DB-01")
def test_cancel_repeated_and_replay_after_cancellation(target):
    order = assert_contract(
        post_order(target, "cancel-1", quantity=3), "createOrder", 201
    )
    endpoint = f"/api/orders/{order['id']}/cancel"
    for _ in range(2):
        cancelled = assert_contract(
            target.request("POST", endpoint, headers=auth()), "cancelOrder", 200
        )
        assert cancelled["id"] == order["id"]
        assert cancelled["state"] == "cancelled"
        assert counts(target) == SEED_STOCK
    replay = assert_contract(
        post_order(target, "cancel-1", quantity=3), "createOrder", 200
    )
    assert replay == cancelled
    assert order_rows(target) == [("alice", "HEADPHONES", 3, "cancelled")]
    assert_reconciled(target)


@pytest.mark.database
@pytest.mark.requirement("DB-01")
def test_insert_failure_rolls_back_inventory_transaction(target):
    # Inject a realistic database failure at second write. The target still
    # executes its actual HTTP handler and SQLite transaction.
    with sqlite3.connect(target.database) as conn:
        conn.execute("""
            CREATE TRIGGER reject_order BEFORE INSERT ON orders
            BEGIN SELECT RAISE(ABORT, 'injected insert failure'); END;
        """)
    failed = assert_contract(post_order(target, "retry-after-fail"), "createOrder", 503)
    assert failed["error"] == "database_error"
    assert counts(target) == SEED_STOCK
    assert order_rows(target) == []
    assert_reconciled(target)
    with sqlite3.connect(target.database) as conn:
        conn.execute("DROP TRIGGER reject_order")
    restored = assert_contract(
        post_order(target, "retry-after-fail"), "createOrder", 201
    )
    assert restored["state"] == "reserved"
    assert counts(target)["HEADPHONES"] == 7
    assert_reconciled(target)


@pytest.mark.database
@pytest.mark.requirement("DB-01")
def test_database_constraints_guard_negative_stock_and_orphans(target):
    conn = sqlite3.connect(target.database)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute("UPDATE products SET stock = -1 WHERE sku = 'CABLE'")
        conn.rollback()
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(
                "INSERT INTO orders VALUES ('orphan','alice','MISSING',1,100,'reserved','x')"
            )
        conn.rollback()
    finally:
        conn.close()
    assert_reconciled(target)


@pytest.mark.diagnostic
@pytest.mark.requirement("OBS-01")
def test_error_correlation_and_auth_redaction(target):
    response = target.request(
        "POST",
        "/api/orders",
        headers={
            "Authorization": "Bearer should-not-leak",
            "Idempotency-Key": "private-key",
        },
        json={"sku": "DO-NOT-LOG-PAYLOAD", "quantity": 1},
    )
    error = assert_contract(response, "createOrder", 401)
    raw = target.log.read_text()
    event = json.loads(raw)
    assert event["status"] == 401
    assert event["request_id"] == error["request_id"]
    assert event["error"] == "unauthorized"
    assert event["method"] == "POST" and event["path"] == "/api/orders"
    assert isinstance(event["duration_ms"], (int, float)) and event["duration_ms"] >= 0
    assert (
        "should-not-leak" not in raw
        and "private-key" not in raw
        and "DO-NOT-LOG-PAYLOAD" not in raw
    )


@pytest.mark.requirement("DB-01")
def test_db_and_api_reconcile_after_mixed_operations(target):
    first = assert_contract(post_order(target, "m1", quantity=2), "createOrder", 201)
    assert_contract(post_order(target, "m2", "CABLE"), "createOrder", 201)
    assert_contract(
        post_order(target, "m3", quantity=1, owner="bob"), "createOrder", 201
    )
    assert_contract(
        target.request("POST", f"/api/orders/{first['id']}/cancel", headers=auth()),
        "cancelOrder",
        200,
    )
    assert_reconciled(target)
    products = assert_contract(
        target.request("GET", "/api/products"), "listProducts", 200
    )
    assert {
        product["sku"]: product["stock"] for product in products["products"]
    } == counts(target)
    assert read_rows(
        target, "SELECT COUNT(*) FROM orders WHERE state = 'reserved'"
    ) == [(2,)]
