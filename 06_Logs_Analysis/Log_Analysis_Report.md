# Log Analysis Report: Order Payment Incident

> Example of investigating an incident through logs: issue discovery, correlation by `trace.id`,
> timeline, root cause hypothesis, and recommendations.
> Data: `sample_logs.jsonl` (27 events, 2026-11-28 14:00–14:08 UTC).

## 1. Executive Summary

| Parameter | Value |
| :--- | :--- |
| **Incident** | 500 errors during checkout due to payment service timeouts |
| **Window** | 2026-11-28 14:03:02 – 14:05:12 UTC (~2 min 10 sec) |
| **Affected Services** | `payments`, `orders`, `api-gateway` |
| **User-Facing Symptom** | "Checkout failed", order not confirmed |
| **503 Responses from payments** | 6 |
| **500 Responses from orders** | 5 |
| **Investigation Priority** | High (affects payment) |

## 2. How the Incident Was Discovered

### Step 1 — Find Server Errors

```kql
http.response.status_code >= 500 | stats count() by service.name
```

Result:

| service.name | count |
| :--- | :---: |
| payments | 6 |
| orders | 5 |
| api-gateway | 2 |

### Step 2 — Identify Error Types

```kql
log.level : "ERROR" | stats count() by error.type
```

| error.type | count |
| :--- | :---: |
| upstream_timeout | 6 |
| downstream_error | 7 |

All 6 `upstream_timeout` errors came from `payments` with the message
`Payment provider timeout: upstream_connect_timeout`.

### Step 3 — Evaluate Response Times

```kql
latency_ms > 1000 | stats avg(latency_ms), max(latency_ms) by service.name
```

| Service | avg latency | max latency |
| :--- | :---: | :---: |
| payments | 1564 ms | 1780 ms |
| orders | 1606 ms | 1802 ms |
| api-gateway | 1560 ms | 1560 ms |

## 3. Correlation by `trace.id`

The key technique is to take the `trace.id` from the first error and examine all events with that ID:

```kql
trace.id : "9c1d2e7a03"
```

| Time | Service | Status | Message |
| :--- | :--- | :---: | :--- |
| 14:03:02.115 | payments | 503 | Payment provider timeout |
| 14:03:02.118 | orders | 500 | Failed to confirm payment for order 1003 |
| 14:03:02.120 | api-gateway | 500 | Upstream request failed |

**Conclusion:** a single user request passes through three services. The primary failure occurred in
`payments`; `orders` and `api-gateway` merely propagated it (cascading failure). The same chain repeats for traces `9c1d2e7a04`, `...a05`, `...a06`, `...a07`.

Control example: trace `e3b71c9901` at 14:03:19 succeeded (201, 220 ms), indicating an intermittent issue rather than a complete provider outage.

## 4. Timeline

| Time (UTC) | Event |
| :--- | :--- |
| 14:00–14:02 | Normal operation: 200/201, latency 38–310 ms |
| 14:01:12–14:01:14 | Spike in login 401 errors (`unknown@example.com`) — separate incident, unrelated to payments |
| **14:03:02** | First `upstream_timeout` in payments → 500 in orders and gateway |
| 14:03:05–14:04:11 | 5 more payment timeouts; orders 1004–1006 not confirmed |
| 14:03:19 | Successful payment — instability, not complete downtime |
| 14:04:02–14:04:04 | Slow GET `/api/v1/orders` (3200 and 4100 ms) — likely queue buildup |
| 14:05:12 | Last timeout |
| 14:06:01 | First successful payment after the incident |
| 14:06–14:08 | System recovered; latency 44–245 ms |

## 5. Root Cause Hypothesis

1. The external payment provider began responding with a delay > 1.5 sec.
2. The `payments` client has a timeout of ~1.5 sec and does not retry → returns 503.
3. The `orders` service does not handle 503 from payments and returns 500 to the user.
4. `api-gateway` forwards 500 without a meaningful message.
5. Some requests to `orders` accumulate in the queue → latency up to 4.1 sec.

**Additional fact:** the 401 spike at 14:01 shares no `trace.id` with payment errors. It is a separate incident (possible password guessing) and should be investigated separately.

## 6. User and Data Impact

- Orders 1003, 1004, and 1006 remained unconfirmed; users saw checkout errors.
- Some orders may remain in status `new` without payment. See the SQL check in
  `04_SQL/Queries.sql`, query 2.3 (order without payment).
- Related defects:
  - `BUG-006` — postal code accepts letters; order data may be invalid.
  - `BUG-008` — slow checkout (> 5 sec) with no loading indicator.
- Separately verified hypothesis: `BUG-001` (total discrepancy) was closed as Not a Bug; the order overview screenshot shows the correct $10.79 recalculation.

## 7. Recommendations

### Immediate (Fix)

1. Add retry with exponential backoff to calls to the payment provider (2–3 attempts) and a Circuit Breaker.
2. Explicitly handle 503 responses from `payments` in `orders`: return a clear response and avoid creating an order in status `paid`.
3. Add a loading indicator to checkout (related to `BUG-008`).

### Monitoring (Detect)

4. Alert on `error.type : "upstream_timeout"` — threshold > 3 in 5 minutes.
5. Alert on `url.path : "/api/v1/checkout" and latency_ms > 3000`.
6. Dashboard: 5xx rate by service + p95 latency by `service.name`.

### Process (Prevent)

7. Add a negative regression scenario for "payment provider unavailable" (mock 503 in automated tests; see `05_Automation/` for a starting point).
8. Include a SQL integrity check for "paid order without payment" in the nightly run (query 7.1 / 2.3 in `04_SQL/Queries.sql`).
9. File a separate ticket for the 401 spike (possible brute force).

## 8. Conclusion

The incident lasted ~2 minutes, was triggered by an external timeout, and was aggravated by a lack of error handling in related services. The main investigative technique was correlation by `trace.id`, which established that the original failure occurred in `payments`, rather than the UI or gateway.

## 9. What I Would Do Differently

- I initially focused on `api-gateway` because it returned 500 to the client. It turned out to be the final service in the chain. Starting from the visible failure is a trap; now I start by taking the `trace.id` and reconstructing the call chain.
- I did not immediately separate the 401 spike from the payment incident because they appeared in the same time window. The absence of a shared `trace.id` established that the events were independent.
- The logs lacked `error.code`: there was only message text. Without a structured code, I had to manually correlate `upstream_timeout` and `downstream_error`. I would add an `error.code` field and an alert before an incident occurs.
- As an exercise, I could intentionally introduce an error into one trace and check whether I can find it in KQL within one minute; this investigation was too straightforward.

> Queries to reproduce the analysis: [`Kibana_KQL_Examples.md`](./Kibana_KQL_Examples.md).
> Source logs: [`sample_logs.jsonl`](./sample_logs.jsonl).
