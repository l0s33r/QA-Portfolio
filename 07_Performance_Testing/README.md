# Performance Testing (Locust)

## Files

| File | Purpose |
| :--- | :--- |
| `locustfile.py` | Load scenarios for the Restful-Booker API |
| `Performance_Test_Plan.md` | Plan: goals, NFRs, workload models, metrics |

## Installation

```bash
pip install locust
```

## Execution

Run only against a disposable, self-hosted loopback Restful-Booker instance. The scenario has write requests and rejects non-loopback hosts. Do not load-test public shared services.

### With the Web Interface

```bash
locust -f locustfile.py --host=http://127.0.0.1:3001
```

Open http://localhost:8089 and specify the number of users and the spawn rate.

### Headless Mode (CI / Reporting)

```bash
locust -f locustfile.py \
  --host=http://127.0.0.1:3001 \
  --headless \
  --users 50 \
  --spawn-rate 5 \
  --run-time 2m \
  --html report.html \
  --csv results
```

## Scenarios

| Method / Endpoint | Weight | Check |
| :--- | :---: | :--- |
| GET /booking | 3 | Status 200, response is an array |
| GET /booking/1 | 2 | Status 200 or 404 |
| POST /booking | 1 | Status 200, includes `bookingid` and `booking` |
| GET /ping | 1 | Service availability |

## Archived Practice Run

Historical headless execution: 10 virtual users (VUs), spawn rate 2 VUs/s, duration 30 s.
Log: `artifacts/locust-run.log`; HTML report: `artifacts/locust-report.html`;
statistics: `artifacts/locust-results_stats.csv`.

| Scenario | Requests | Avg | p95* | Max | Failures |
| :--- | :---: | :---: | :---: | :---: | :---: |
| GET /booking | 63 | 343 ms | 330 ms | 667 ms | 0 |
| POST /booking | 19 | 182 ms | 490 ms | 492 ms | 0 |
| GET /booking/1 | 26 | 216 ms | 500 ms | 507 ms | 0 |
| GET /ping | 15 | 216 ms | 600 ms | 601 ms | 0 |
| **Total** | **123** | **276 ms** | **500 ms** | **667 ms** | **0 (0%)** |

\* Locust's p95 is approximate (bucket rounding), so it may differ from Max in individual rows.

Throughput: 4.23 req/s. Pilot observations only; not evidence of production capacity: p95 GET /booking = 330 ms (< 1000 ms), p95 POST /booking = 490 ms (< 1500 ms), failure rate 0%.

> Historical evidence is retained for analysis, not as permission to repeat load on a shared demo. Future runs must target a local, disposable instance. The [Quality Lab](../14_Quality_Lab) also has a small local read-only probe.

## Demonstrated Skills

- Load modeling (`HttpUser`, `task`, `wait_time`).
- Scenario weights and realistic think time.
- Custom response checks using `catch_response=True` / `response.failure()`.
- Checking JSON structure under load, not just the status code.
- Understanding metrics: avg, p95/p99, RPS, failure rate, concurrency.
- Headless execution and HTML/CSV report generation.
