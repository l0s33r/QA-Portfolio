"""Black-box contract checks and independent SQL oracles."""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

from jsonschema import Draft202012Validator

CONTRACT = json.loads(
    (
        Path(__file__).resolve().parents[1] / "contracts" / "api-contract.json"
    ).read_text()
)
# Test-side expectations are deliberately not imported from the service.
SEED_STOCK = {"CABLE": 1, "HEADPHONES": 8}
SEED_PRICES = {"CABLE": 1599, "HEADPHONES": 12999}


def auth(owner="alice"):
    return {"Authorization": f"Bearer qa-{owner}"}


def post_order(target, key, sku="HEADPHONES", quantity=1, owner="alice"):
    return target.request(
        "POST",
        "/api/orders",
        headers={**auth(owner), "Idempotency-Key": key},
        json={"sku": sku, "quantity": quantity},
    )


def assert_contract(response, operation: str, expected_status: int):
    definition = CONTRACT["operations"][operation]
    assert response.status_code == expected_status, (
        f"{operation}: expected {expected_status}, actual {response.status_code}: "
        f"{response.text[:500]}"
    )
    assert response.request.method == definition["method"]
    assert response.headers["Content-Type"].split(";")[0] == "application/json"
    request_id = response.headers["X-Request-ID"]
    assert re.fullmatch(r"[0-9a-f]{32}", request_id)
    schema = CONTRACT["schemas"][definition["responses"][str(expected_status)]]
    document = response.json()
    Draft202012Validator(schema).validate(document)
    if expected_status >= 400:
        assert document["request_id"] == request_id
    if expected_status == 201:
        assert response.headers["Location"] == f"/api/orders/{document['id']}"
    return document


def read_rows(target, sql, args=()):
    # No application data access code is reused for assertions.
    conn = sqlite3.connect(f"{target.database.as_uri()}?mode=ro", uri=True)
    try:
        return conn.execute(sql, args).fetchall()
    finally:
        conn.close()


def counts(target):
    return dict(read_rows(target, "SELECT sku, stock FROM products ORDER BY sku"))


def order_rows(target):
    return read_rows(
        target, "SELECT owner, sku, quantity, state FROM orders ORDER BY id"
    )


def assert_reconciled(target):
    result = read_rows(
        target,
        """
        SELECT p.sku, p.stock, COALESCE(SUM(CASE WHEN o.state = 'reserved'
          THEN o.quantity ELSE 0 END), 0) AS reserved
        FROM products p LEFT JOIN orders o ON o.sku = p.sku
        GROUP BY p.sku, p.stock
        """,
    )
    assert {
        sku: available + reserved for sku, available, reserved in result
    } == SEED_STOCK
    assert all(available >= 0 for _, available, _ in result)
    assert read_rows(target, "PRAGMA foreign_key_check") == []
    assert read_rows(target, "PRAGMA integrity_check") == [("ok",)]
