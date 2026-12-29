# SQL data-quality checks

[Русское краткое описание и кейсы SQL](../REVIEW.ru.md#sql--etl-сверка-качества) · [Evidence map](../REVIEW.md)

The exercise uses a synthetic shop schema with customers, orders, payments,
products, categories, order items and reviews. The original schema targets
MySQL/MariaDB; the runner adapts the supported subset to real in-memory SQLite
and enables foreign-key checks. It does **not** claim that SQLite reproduces
MySQL query plans, enum semantics or decimal storage exactly.

| File | Purpose |
|---|---|
| schema.sql | Seven related tables, constraints and deliberately imperfect data |
| Queries.sql | 26 SELECT checks (JOIN, CTE, aggregates, window functions, data integrity) |
| Expected_Results.json | Independent result expectations including counts, keys and value prefixes |
| run_checks.py | Executes every query, compares with oracle; exits nonzero on failure |
| artifacts/query-results.log | Actual English run output, 26 result checks |

## Run

~~~bash
python 04_SQL/run_checks.py
python 04_SQL/run_checks.py --json
python -m pytest tests/
~~~

## Selected fixture expectations

| Query | Expected outcome |
|---|---|
| 1.2 | No negative price rows |
| 1.3 | Active SKU-003 has zero stock |
| 2.3 | Order 10 is paid but missing its payment |
| 4.4 | Order 8 is a draft without items; clarify whether this is valid |
| 5.2 | Tie at revenue 15.99 produces equal RANK/DENSE_RANK, followed by rank gap |
| 6.2 | Aggregate anomaly keys: 4, 5, 10 |
| 7.1 | Order 4 amount differs from line sum by 84.01 |
| 7.2 | Order 5 cancelled but successful payment |
| 7.5 | Customer 3 has optional NULL phone; diagnostic, not a violation |
| 7.6 | No order from a blocked customer |
| 8.3 | Status totals and counts reconcile with seed |

A known dirty-data query is expected to locate the anomaly, not return zero rows.
The helper suite deliberately changes two order totals and confirms that the query
still executes but the independent result oracle rejects it. The stored fixtures
include historical decimal values; monetary comparison tolerates half a cent to
account for SQLite floating representation. The separate local Quality Lab uses
integer cents for actual transaction validation.

For MySQL practice, initialize a dedicated disposable database and execute the schema
and queries there; do not run the schema's DROP statements against an existing
database. MySQL execution and query plans are future verification, not claimed here.
