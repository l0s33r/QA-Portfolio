"""Run the shop SQL collection and compare outcomes with independent fixture expectations.

The source schema targets MySQL. SQLite is a portable check of query semantics,
not a claim of identical MySQL behavior or query plans.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sqlite3
from collections import Counter
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).parent


def strip_comments(sql: str) -> str:
    return "\n".join(
        line for line in sql.splitlines() if not line.lstrip().startswith("--")
    )


def statements(sql: str) -> list[str]:
    # sqlite3.complete_statement respects quoted semicolons.
    pending = ""
    queries = []
    for character in strip_comments(sql):
        pending += character
        if character == ";" and sqlite3.complete_statement(pending):
            queries.append(pending.strip())
            pending = ""
    if pending.strip():
        queries.append(pending.strip())
    return queries


def adapt_for_sqlite(schema: str) -> str:
    schema = schema.replace(
        "INT PRIMARY KEY AUTO_INCREMENT", "INTEGER PRIMARY KEY AUTOINCREMENT"
    )
    schema = schema.replace("TINYINT(1)", "INTEGER")
    schema = re.sub(r"ENUM\([^)]*\)", "TEXT", schema)
    schema = re.sub(r"UNIQUE KEY \w+ \(([^)]*)\)", r"UNIQUE (\1)", schema)
    return schema


def initialize(connection: sqlite3.Connection) -> None:
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(
        adapt_for_sqlite((ROOT / "schema.sql").read_text(encoding="utf-8"))
    )


def equivalent(expected, actual) -> bool:
    if isinstance(expected, float) and isinstance(actual, (int, float)):
        return math.isclose(expected, actual, abs_tol=0.005, rel_tol=0)
    return expected == actual


def verify_rows(rows, expectation: dict) -> list[str]:
    failures = []
    if len(rows) != expectation["count"]:
        failures.append(f"expected {expectation['count']} rows, got {len(rows)}")
    if "first_column" in expectation:
        expected = Counter(expectation["first_column"])
        actual = Counter(row[0] for row in rows)
        if expected != actual:
            failures.append(
                f"expected first column {dict(expected)}, got {dict(actual)}"
            )
    for sample in expectation.get("contains", []):
        found = any(
            len(row) >= len(sample)
            and all(
                equivalent(expected, actual) for expected, actual in zip(sample, row)
            )
            for row in rows
        )
        if not found:
            failures.append(f"missing expected row prefix {sample!r}")
    return failures


def execute_checks(
    connection: sqlite3.Connection, expectations: dict | None = None
) -> list[dict]:
    if expectations is None:
        expectations = json.loads(
            (ROOT / "Expected_Results.json").read_text(encoding="utf-8")
        )
    queries = statements((ROOT / "Queries.sql").read_text(encoding="utf-8"))
    if len(queries) != len(expectations):
        raise ValueError(f"Expected {len(expectations)} queries, found {len(queries)}.")
    results = []
    for index, query in enumerate(queries, start=1):
        expectation = expectations[f"{index:02d}"]
        result = {
            "query": index,
            "label": expectation["label"],
            "expected": expectation,
            "errors": [],
        }
        try:
            cursor = connection.execute(query)
            rows = cursor.fetchall()
            result.update(
                columns=[item[0] for item in cursor.description or []], rows=rows
            )
            result["errors"] = verify_rows(rows, expectation)
        except sqlite3.Error as error:
            result.update(columns=[], rows=[], errors=[str(error)])
        results.append(result)
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--json", action="store_true", help="Machine-readable check results"
    )
    args = parser.parse_args(argv)
    with closing(sqlite3.connect(":memory:")) as connection:
        initialize(connection)
        results = execute_checks(connection)
    failed = sum(bool(result["errors"]) for result in results)
    if args.json:
        print(
            json.dumps(
                {"executed": len(results), "failed": failed, "results": results},
                indent=2,
            )
        )
    else:
        print("Schema initialized; fixture expectations evaluated.\n")
        for result in results:
            print(f"--- query {result['query']:02d}: {result['label']} ---")
            print(f"columns: {result['columns']}")
            print(f"rows: {len(result['rows'])}")
            for row in result["rows"][:12]:
                print("  ", row)
            for error in result["errors"]:
                print(f"ERROR: {error}")
            print("FAIL" if result["errors"] else "PASS")
            print()
        print(f"Queries executed: {len(results)}")
        print(f"Expectation failures: {failed}")
    return int(failed > 0)


if __name__ == "__main__":
    raise SystemExit(main())
