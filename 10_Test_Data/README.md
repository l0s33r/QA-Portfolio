# Test Data Generation

## Files

| File | Purpose |
| :--- | :--- |
| `generate_data.py` | Standard-library generator: customers, products, bookings |
| `artifacts/generated-data.json` | Actual output: 10 customers, 10 products, 5 bookings |
| `artifacts/generated-inserts.sql` | Ready-to-run INSERT statements for the database in `04_SQL/schema.sql` |

## Execution

```bash
python generate_data.py
```

`random.seed(42)` is required: the data is reproducible and can be referenced in a bug report.

## Run Output

The following original console output is retained verbatim as run evidence.

```
customers: 10, products: 10, bookings: 5
 клиентов с NULL в phone: 2
 товаров с stock=0: 1
 броней с additionalneeds: 2
```

The data includes deliberate edge cases:

- `phone = NULL` for some customers — required-field checks;
- a product with `stock_qty = 0` — active storefront listing without stock;
- `additionalneeds = None` for some bookings — optional API field checks.

## Why This Helps QA

- Avoid manually inventing data for every negative scenario.
- A consistent seed produces the same set, making bugs reproducible.
- JSON is ready for Postman (`POST /booking`); SQL is ready for the test database.

## Possible Improvements

Add `Faker` for realistic names/addresses and `hypothesis` for property-based tests if the project uses those libraries. The standard library is intentional here so the script runs without installing dependencies.
