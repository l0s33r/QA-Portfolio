# Database Testing (SQL)

## Files

| File | Purpose |
| :--- | :--- |
| `schema.sql` | Online shop database schema + test data with deliberate anomalies |
| `Queries.sql` | 20+ queries: JOIN, GROUP BY / HAVING, subqueries, window functions, CTEs, integrity checks |

## Data Model

```
categories ──< products ──< order_items >── orders >── customers
                  │                            │
                  │                            └──< payments
                  └──< reviews >── customers
```

| Table | Sample Rows | Checks |
| :--- | :---: | :--- |
| `categories` | 4 | Category activity, hierarchy |
| `products` | 10 | Prices, stock, activity |
| `customers` | 7 | Required fields, blocks |
| `orders` | 10 | Statuses, amounts, dates |
| `order_items` | 12 | Order prices, quantities, amounts |
| `payments` | 7 | Statuses, amounts, order relationships |
| `reviews` | 8 | Ratings 1–5, moderation |

## Deliberate Data Anomalies

This dirty data ensures the QA queries have something to find:

| # | Anomaly | Location |
| :--- | :--- | :--- |
| 1 | `total_amount` = 100.00, but order item sum = 15.99 | Order #4 |
| 2 | Canceled order with a successful payment | Order #5 |
| 3 | Status `paid`, but no payment | Order #10 |
| 4 | `stock_qty = 0`, but the product is active | Product SKU-003 |
| 5 | Reviews have not been moderated | Reviews #4, #6 |
| 6 | Customer is blocked | `blocked@example.com` |

## Running the Checks

### MySQL / MariaDB

```bash
mysql -u root -p < schema.sql
mysql -u root -p shop < Queries.sql
```

### PostgreSQL (Adaptation)

```sql
-- AUTO_INCREMENT -> SERIAL / GENERATED ALWAYS AS IDENTITY
-- TINYINT(1)      -> BOOLEAN
-- ENUM(...)       -> CREATE TYPE ... AS ENUM (...)
-- Backticks -> double quotes (if needed)
```

### SQLite (Quick Check Without a Server)

`run_checks.py` adapts the schema to SQLite (`ENUM` → `TEXT`, `AUTO_INCREMENT` → `AUTOINCREMENT`,
`TINYINT(1)` → `INTEGER`, `UNIQUE KEY` → `UNIQUE`) and executes every query from `Queries.sql`:

```bash
python run_checks.py > artifacts/query-results.log
```

I made this specifically so checks can be run without installing MySQL.
The actual output is in `artifacts/query-results.log`: 26 queries, no errors.

## Sample Findings (Query Results)

| Query | Finding |
| :--- | :--- |
| 7.1 · order total ≠ item sum | Order #4: 84.01 discrepancy |
| 7.2 · canceled but paid | Order #5 |
| 2.3 · paid without payment | Order #10 |
| 1.3 · active but out of stock | SKU-003 |
| 6.2 · anomaly summary | Orders #4, #5, #10 |

## Demonstrated SQL Skills

- `SELECT`, `WHERE`, `ORDER BY`, `LIMIT` — basic selection.
- `INNER JOIN`, `LEFT JOIN`, `NOT EXISTS` — table relationships and missing records.
- `GROUP BY` + `HAVING` — aggregation and filtering after grouping.
- Subqueries: `IN`, `NOT IN`, scalar and correlated.
- Window functions: `ROW_NUMBER`, `RANK`, `DENSE_RANK`, running totals.
- CTE (`WITH`), `UNION ALL` — readable multistep checks.
- `EXPLAIN`, indexes — basic performance assessment.
- Data quality checks: duplicates, NULL values, inconsistent amounts, invalid dates.

> Why QA needs SQL: verify data after automated tests, detect discrepancies between the UI and the database, prepare test data, and investigate incidents from logs.

## Why These Checks?

I deliberately did not clean the test data. A real database always contains special characters, missing fields, and discrepancies between orders and payments. Perfect data would give SQL checks nothing to find and would not demonstrate the intended skill. The schema therefore contains six known anomalies; queries 6.2 and 7.x find them through rules (amount, status, existence of a relationship) rather than specific IDs.

I initially wrote `HAVING` with the `diff` alias; it worked in SQLite, but repeating the expression is more reliable in MySQL. `Queries.sql` uses a version that is equally readable in both databases.
