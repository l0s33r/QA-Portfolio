"""Regression tests for actual SQL, data generation, and evidence reporting."""

from __future__ import annotations

import importlib.util
import json
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load module {name} from {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


run_checks = load_module("run_checks", ROOT / "04_SQL" / "run_checks.py")
generate_data = load_module("generate_data", ROOT / "10_Test_Data" / "generate_data.py")
generate_dashboard = load_module(
    "generate_dashboard", ROOT / "Reports" / "generate_dashboard.py"
)


def test_run_checks_cli_validates_business_results():
    process = subprocess.run(
        [sys.executable, str(ROOT / "04_SQL" / "run_checks.py"), "--json"],
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(process.stdout)
    assert data["executed"] == 26
    assert data["failed"] == 0
    results = {item["query"]: item for item in data["results"]}
    assert results[19]["rows"] == [[4, 100, 15.99, 84.01]]
    assert results[20]["rows"] == [[5, "cancelled", "success", 19.99]]
    assert results[6]["rows"][0][0] == 10
    assert all(not item["errors"] for item in results.values())


def test_sql_oracle_is_not_just_query_execution():
    with closing(sqlite3.connect(":memory:")) as db:
        run_checks.initialize(db)
        # A syntactically valid query must fail its fixture oracle when the known
        # discrepancy is repaired. A new anomaly must also be noticed.
        db.execute("UPDATE orders SET total_amount = 15.99 WHERE id = 4")
        db.execute("UPDATE orders SET total_amount = 999 WHERE id = 1")
        results = {item["query"]: item for item in run_checks.execute_checks(db)}
        assert results[19]["errors"]
        assert results[19]["rows"][0][0] == 1
        assert results[18]["errors"]


def test_statement_split_respects_semicolon_in_literal():
    assert run_checks.statements("SELECT 'a;b'; SELECT 2;") == [
        "SELECT 'a;b';",
        "SELECT 2;",
    ]


def build_generated():
    generate_data.random.seed(42)
    return (
        generate_data.make_customers(),
        generate_data.make_products(),
        generate_data.make_bookings(),
    )


def test_generate_data_is_deterministic():
    assert build_generated() == build_generated()


def test_generate_data_counts_and_edge_cases():
    customers, products, bookings = build_generated()
    assert (len(customers), len(products), len(bookings)) == (10, 10, 5)
    assert len({c["email"] for c in customers}) == 10
    assert len({p["sku"] for p in products}) == 10
    assert sum(c["phone"] is None for c in customers) == 2
    assert sum(p["stock_qty"] == 0 for p in products) == 1
    assert all(
        b["bookingdates"]["checkout"] > b["bookingdates"]["checkin"] for b in bookings
    )
    assert (
        generate_data.make_bookings(40)[-1]["bookingdates"]["checkout"] > "2026-03-01"
    )


def test_generated_sql_executes_into_real_fixture_schema_without_collision():
    customers, products, _ = build_generated()
    # Include a quote to ensure literal escaping is part of the oracle.
    customers[0]["full_name"] = "QA O'Neil"
    with closing(sqlite3.connect(":memory:")) as db:
        run_checks.initialize(db)
        db.executescript(generate_data.to_sql(customers, products))
        assert db.execute("SELECT COUNT(*) FROM customers").fetchone() == (17,)
        assert db.execute("SELECT COUNT(*) FROM products").fetchone() == (20,)
        assert db.execute(
            "SELECT category_id FROM products WHERE id = 1001"
        ).fetchone() == (2,)
        assert db.execute(
            "SELECT full_name FROM customers WHERE id = 1001"
        ).fetchone() == ("QA O'Neil",)
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []


def test_dashboard_uses_historical_artifacts_without_claiming_live_status():
    data = generate_dashboard.collect()
    assert {
        "ui",
        "api",
        "sql",
        "mobile",
        "load",
        "a11y",
        "bugs",
        "screenshots",
    } <= data.keys()
    assert data["ui"]["passed"] == 26
    assert data["mobile"]["xfailed"] == 12
    assert data["api"]["assertions"] == 32
    assert data["sql"]["queries"] == 26
    assert data["sql"]["expectation_failures"] == 0
    assert "not live CI status" in data["scope"]


def test_dashboard_missing_or_failed_evidence_is_not_green(tmp_path):
    data = generate_dashboard.collect(tmp_path)
    assert data["ui"]["passed"] is None
    assert data["sql"]["queries"] is None
    assert data["a11y"]["violations"] is None
    empty = generate_dashboard.render(data)
    assert "Unavailable" in empty
    assert "100.0%" not in empty

    path = tmp_path / "05_Automation/artifacts/pytest-run.log"
    path.parent.mkdir(parents=True)
    path.write_text("=== 2 failed, 8 passed in 1.00s ===\n")
    api_path = tmp_path / "03_API_Testing/artifacts/newman-run.log"
    api_path.parent.mkdir(parents=True)
    api_path.write_text("│ requests │ 10 │ 0 │\n│ assertions │ 10 │ 3 │\n")
    degraded = generate_dashboard.collect(tmp_path)
    assert degraded["ui"]["failed"] == 2
    assert degraded["api"]["failed"] == 3
    rendered = generate_dashboard.render(degraded)
    assert "80.0%" in rendered and "70.0%" in rendered
    assert "100.0%" not in rendered


def test_public_postman_collection_cannot_send_mutating_requests():
    collection = json.loads(
        (ROOT / "03_API_Testing/Demo_API.postman_collection.json").read_text()
    )
    environment = json.loads(
        (ROOT / "03_API_Testing/Demo_API.postman_environment.json").read_text()
    )

    def walk(items):
        for item in items:
            if "item" in item:
                yield from walk(item["item"])
            else:
                yield item

    requests = list(walk(collection["item"]))
    assert len(requests) == 4
    assert all(item["request"]["method"] == "GET" for item in requests)
    assert all("body" not in item["request"] for item in requests)
    assert "pm.sendRequest" not in json.dumps(collection)
    assert {item["key"] for item in environment["values"]} == {"baseUrl"}
