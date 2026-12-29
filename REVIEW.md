# QA / SQL — five-minute evidence map

[Русский](REVIEW.ru.md)

These artifacts are from practice targets and synthetic datasets, not from employers or customers. CI results measure the repository, not the applicant's independently certified ability.

## QA: three technical cases

| Scenario | Product risk | Evidence |
|---|---|---|
| Two clients compete for the last item | Overselling and inconsistent inventory | [API concurrency and database reconciliation](14_Quality_Lab/tests/test_api.py), [contract](14_Quality_Lab/contracts/api-contract.json) |
| Retry and conflicting idempotency key | Duplicate writes and wrong state | [API tests](14_Quality_Lab/tests/test_api.py), [requirements](14_Quality_Lab/contracts/requirements.json) |
| Stock changes between display and confirmation | False UI confirmation | [Playwright browser/API cases](14_Quality_Lab/tests/test_ui.py), [strategy](14_Quality_Lab/TEST_STRATEGY.md) |

[Recorded quality gate: 54 tests including browser checks; 11/11 requirements GO](https://github.com/l0s33r/QA-Portfolio/actions/runs/52381010422) · [Current workflow runs](https://github.com/l0s33r/QA-Portfolio/actions/workflows/quality-lab.yml).

## SQL / ETL: data quality

Seven related tables with deliberately seeded defects. [26 executable queries](04_SQL/Queries.sql), [independent expected results](04_SQL/Expected_Results.json), [captured result log](04_SQL/artifacts/query-results.log).

- Paid order 10 with no payment record.
- Order 4 differs from its line-item sum by 84.01.
- Cancelled order 5 with a successful payment.
- Revenue tie: RANK/DENSE_RANK behavior.

A query can execute successfully and still violate the business contract. The oracle compares keys, values and row counts, and regression tests mutate data to ensure the checks detect incorrect results. [Execution and SQLite/MySQL limitations](04_SQL/README.md).

```sh
python 04_SQL/run_checks.py
python 04_SQL/run_checks.py --json
```

[Full QA lab setup](14_Quality_Lab/README.md) · [Defects](02_Bug_Reports) · [Log analysis](06_Logs_Analysis). No employer systems or private datasets are required.
