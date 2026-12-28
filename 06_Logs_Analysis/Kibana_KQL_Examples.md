# Kibana / KQL — Query Examples

> The file `sample_logs.jsonl` contains anonymized microservice logs
> (`api-gateway`, `orders`, `payments`, `auth`) with ECS-format fields.
> The queries below can be used in Kibana → Discover / Lens / Alerts.

## 0. Setup

Index pattern: `app-logs-*` (for the demo, upload `sample_logs.jsonl` via **Stack Management → Kibana → Index Patterns / Data Views**).

Main fields:

| Field | Description |
| :--- | :--- |
| `@timestamp` | Event time (ISO 8601, UTC) |
| `log.level` | INFO / WARN / ERROR |
| `service.name` | Source service |
| `trace.id` | Distributed trace identifier |
| `http.response.status_code` | HTTP status |
| `latency_ms` | Request duration, ms |
| `error.type` | Error type |
| `event.action`, `event.outcome` | Action and outcome (for auth) |
| `url.path` | Request path |

---

## 1. Basic Search

```kql
*
```
All logs within the selected time range.

```kql
service.name : "payments"
```
Only logs from the payment service.

```kql
service.name : "payments" and log.level : "ERROR"
```
Payment service errors.

---

## 2. Finding 5xx Errors

```kql
http.response.status_code >= 500
```
All server errors.

```kql
http.response.status_code >= 500 and service.name : "payments"
```
5xx errors only in the payment service (6 events with status 503 in the demo).

```kql
http.response.status_code : 503 and error.type : "upstream_timeout"
```
External provider timeouts.

**Group by service:**

```kql
http.response.status_code >= 500 | stats count() by service.name
```

**Group by error type:**

```kql
log.level : "ERROR" | stats count() by error.type
```

---

## 3. Slow Requests (Performance)

```kql
latency_ms > 3000
```
Requests slower than the 3-second threshold.

```kql
latency_ms > 3000 and service.name : "orders"
```
Slow order requests (2 events at 14:04 in the demo).

```kql
url.path : "/api/v1/checkout" and latency_ms > 1000
```
Slow checkout.

**Average and maximum latency by service (Lens / TSVB):**

```kql
* | stats avg(latency_ms), max(latency_ms) by service.name
```

---

## 4. Tracing by `trace.id`

```kql
trace.id : "9c1d2e7a03"
```
All logs for a single distributed request, showing the chain
`api-gateway → orders → payments` with the same `trace.id`.

```kql
trace.id : "9c1d2e7a03" and log.level : "ERROR"
```
Only errors within a specific trace.

```kql
trace.id : "9c1d2e7a*" and http.response.status_code >= 500
```
Search by trace prefix (wildcard).

**Practical tip:** copy the `trace.id` from an error in the interface and paste it into the KQL search bar to see the entire request path. It is faster than investigating services one at a time.

---

## 5. Authentication Errors and Suspicious Activity

```kql
event.action : "login" and event.outcome : "failure"
```
Failed login attempts.

```kql
event.action : "login" and event.outcome : "failure" and user.email : "unknown@example.com"
```
Suspicious attempts from one address.

```kql
http.response.status_code : 401 | stats count() by user.email
```
401 counts by user, to help distinguish brute-force activity from isolated errors.

---

## 6. Filters by Text and Field Presence

```kql
message : *timeout*
```
Messages containing `timeout` (wildcard within the value).

```kql
error.type : *
```
Events with an existing `error.type` field (i.e. errors).

```kql
not service.name : "api-gateway"
```
Exclude a service (equivalent to `NOT` in Lucene).

```kql
service.name : ("orders" or "payments")
```
Multiple services in one condition.

---

## 7. Time Range in a Query

```kql
@timestamp >= "2026-11-28T14:03:00" and @timestamp <= "2026-11-28T14:06:00"
```
Explicit time range (useful for an incident report).

```kql
log.level : "ERROR" and @timestamp >= "2026-11-28T14:03:00"
```
Errors since the beginning of the incident.

---

## 8. Alert Examples (Kibana Rules)

| Rule | KQL Condition | Threshold |
| :--- | :--- | :--- |
| Increase in 5xx errors | `http.response.status_code >= 500` | > 10 in 5 min |
| Payment timeouts | `error.type : "upstream_timeout"` | > 3 in 5 min |
| Slow checkout | `url.path : "/api/v1/checkout" and latency_ms > 3000` | > 5 in 10 min |
| Login brute force | `event.outcome : "failure" and event.action : "login"` | > 20 in 5 min |

---

## 9. KQL vs Lucene (Reference)

| Task | KQL | Lucene |
| :--- | :--- | :--- |
| Equality | `service.name : "orders"` | `service.name:"orders"` |
| Range | `latency_ms > 3000` | `latency_ms:[3000 TO *]` |
| Wildcard | `message : *timeout*` | `message:*timeout*` |
| Exclusion | `not log.level : "INFO"` | `NOT log.level:"INFO"` |
| Grouping | `service.name : ("orders" or "payments")` | `service.name:(orders OR payments)` |

> In KQL, quotation marks are needed only for the values themselves, while multiple values are grouped in parentheses, as shown above.

---

## 10. Related Bug Reports

| Log Observation | Related Defect |
| :--- | :--- |
| 500 at checkout when payments returns 503 | [`BUG-008`](../02_Bug_Reports/Bug_Reports.md) — slow/unstable checkout |
| Increase in 401 errors at login | Independent incident; `BUG-002` (hidden validation) was closed as Not a Bug |
| `latency_ms > 3000` for `performance_glitch_user` | `BUG-008` — slow checkout |

Full incident analysis: [`Log_Analysis_Report.md`](./Log_Analysis_Report.md).
