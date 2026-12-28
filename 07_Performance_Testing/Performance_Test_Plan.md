# Performance Test Plan

> Basic level: demonstrates an understanding of metrics, workload models, and NFRs.
> System under test: Restful-Booker API (https://restful-booker.herokuapp.com).

## 1. Goals

1. Evaluate API behavior as load increases.
2. Verify that response time and error rate meet target non-functional requirements (NFRs).
3. Find the point at which degradation begins (breathing point / saturation).
4. Prepare a report with development team recommendations.

## 2. Non-Functional Requirements (NFRs)

| Metric | Target |
| :--- | :--- |
| Average Response GET /booking | < 500 ms |
| p95 Response GET /booking | < 1000 ms |
| p95 Response POST /booking | < 1500 ms |
| Error Rate (4xx/5xx, excluding expected responses) | < 1% |
| Availability | ≥ 99.5% |
| Maximum Concurrent Load | 50 virtual users (VUs) |

## 3. Workload Model

| Scenario | VUs | Ramp Step | Duration | Goal |
| :--- | :---: | :--- | :--- | :--- |
| Smoke | 5 | — | 1 min | Verify scenarios under minimal load |
| Ramp-up | 5 → 50 | +5 every 30 s | 5 min | Find the degradation point |
| Steady state | 50 | — | 5 min | Stability under constant load |
| Stress | 50 → 100 | +10 every 30 s | 3 min | Behavior beyond SLA limits |
| Recovery | 50 → 0 | — | 2 min | Recovery after load removal |

**Think time:** 1–3 seconds between requests (`between(1, 3)` in Locust).

## 4. Scenarios (Weights)

| Scenario | Method / Endpoint | Weight | Type |
| :--- | :--- | :---: | :--- |
| Booking list | GET /booking | 3 | Read |
| Booking by ID | GET /booking/1 | 2 | Read |
| Create booking | POST /booking | 1 | Write |
| Availability check | GET /ping | 1 | Health |

Read-to-write ratio ≈ 5:1, typical for product/order detail pages.

## 5. Metrics and Their Meaning

| Metric | Measures | Importance |
| :--- | :--- | :--- |
| Average response time | Average response latency | Overall user experience |
| p95 / p99 | 95th / 99th percentile | Worst cases users notice |
| RPS (requests per second) | Throughput | Number of requests the system can handle |
| Failure rate | Error percentage | Critical for payments and orders |
| Concurrency | Concurrent VUs | Load on connections/threads |

## 6. Environment

| Parameter | Value |
| :--- | :--- |
| Host | https://restful-booker.herokuapp.com |
| Tool | Locust 2.x (Python) |
| Local execution | `locust -f locustfile.py --host=...` |
| Headless | `locust -f locustfile.py --host=... --headless -u 50 -r 5 -t 5m --html report.html` |
| Agent OS | Windows 11 / Ubuntu 22.04 |

> Caution: the public demo server is a shared resource. Do not run aggressive
> stress tests (100+ VUs) unnecessarily; use a local API instance for training.

## 7. Pass / Fail Criteria

- ✅ **Pass:** p95 meets NFRs, errors < 1%, and the system recovers after load removal.
- ❌ **Fail:** p95 > 2× threshold, 5xx rate > 1%, or 5xx responses persist after load removal.

## 8. Risks

| Risk | Mitigation |
| :--- | :--- |
| Demo server may throttle requests | Use a local Docker instance |
| Network latency distorts results | Record agent geography and repeat the run |
| Test data pollutes the database | Use dedicated test bookings / cleanup |

## 9. Actual Results (Pilot Run)

A short run was performed: 10 VUs, 2 VUs/s, 30 s. Full report: `artifacts/locust-report.html`.

| Metric | NFR | Actual | Verdict |
| :--- | :--- | :--- | :--- |
| Avg, all scenarios | — | 276 ms | — |
| p95, GET /booking | < 1000 ms | 330 ms | ✅ |
| p95, POST /booking | < 1500 ms | 490 ms | ✅ |
| Error rate | < 1% | 0% (0/123) | ✅ |
| RPS | — | 4.23 | — |

The full 50-VU scenario was not run because the public demo server is a shared resource.
The plan remains applicable to a local API instance.

## 10. Report

The final report contains:
- response time / RPS / failures graphs;
- a per-scenario table (avg, p95, p99, failure rate);
- comparison with NFRs (Go / No-Go);
- recommendations (e.g., add caching, optimize a query, increase the connection pool).
