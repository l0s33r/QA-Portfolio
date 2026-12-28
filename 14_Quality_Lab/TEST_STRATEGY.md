# Risk-based test strategy — inventory reservation

## 1. Scope and stakeholders

This is a practice product, not commercial experience. Assume a customer can
reserve a limited-stock SKU, see their own reservation and cancel it. Product
quality is defined by the documented contract, not implementation internals:
inventory must reconcile, money uses integer cents, and the response reflects
committed state. The consequences are analogous to real ecommerce overselling,
billing defects and cross-account disclosure.

The fixture starts from a known state: CABLE stock 1 at 1599 cents; HEADPHONES
stock 8 at 12999 cents; no orders. Each case owns a new database and HTTP
server. Tests can run individually, in any order, without contaminating another
case or an external service.

## 2. Test design and priorities

| Requirement | Priority | Technique and representative automated cases | Expected invariant |
|---|---|---|---|
| CAT-01 | P1 | Schema and seed oracle: test_catalog_contract_and_seed | Correct SKU/stock/price types and values |
| ORD-01 | P0 | Boundary values and temporal price: test_reservation_price_location_and_persistence; test_order_keeps_price_when_catalog_changes | 1 and 5 accepted when available; total equals quantity × captured unit price; Location detail agrees |
| VAL-01 | P0 | Equivalence classes / boundaries: test_invalid_order_has_no_side_effects; test_protocol_validation; test_invalid_product_or_stock_rolls_back | Rejected inputs produce documented status/code, zero order/stock changes |
| AUT-01 | P0 | Authorization decision table: test_unauthorized_create; test_object_access_is_scoped_to_owner | Anonymous 401; authenticated nonowner 404; no leakage or cancellation |
| IDE-01 | P0 | State transition / retry table: test_replay_and_conflicting_payload; test_concurrent_retries_same_key | Same owner/key and payload returns same ID; mismatch 409; no duplicate decrement |
| CON-01 | P0 | Two-client interleaving: test_two_buyers_competing_for_last_unit | Exactly one 201, one 409, one reservation, zero remaining stock |
| CAN-01 | P0 | State transition: test_cancel_repeated_and_replay_after_cancellation | Cancel releases stock once; replay does not revive a cancelled order |
| DB-01 | P0 | SQL reconciliation, fault injection: test_insert_failure_rolls_back_inventory_transaction; test_database_constraints_guard_negative_stock_and_orphans; test_db_and_api_reconcile_after_mixed_operations | Atomic rollback, nonnegative inventory, no foreign-key anomalies, valid database |
| UI-01 | P0 | Critical-path browser against actual API: test_user_reserves_and_cancels_browser_api_database; keyboard case | UI state, price, API detail and SQL agree; form is keyboard operable |
| UI-02 | P1 | Exploratory state drift: test_stale_stock_rejection_is_not_false_success | Stale UI never implies success after another buyer reserves last unit |
| OBS-01 | P1 | Error diagnosis and redaction: test_error_correlation_and_auth_redaction | Request ID matches log; status/error/path present; bearer token, key and payload not logged |

### Quantity boundary/equivalence matrix

| Quantity | Expected if stock sufficient |
|---|---|
| -1 / 0 / 6 | 422 |
| 1 / 5 | 201 on fresh request |
| true / string / fraction / null / absent | 422; no implicit conversion |
| 2 when remaining stock is 1 | 409; no side effect |

### Ownership and idempotency state table

| Context | GET own/other order | Reserve same key | Cancel |
|---|---|---|---|
| No valid fixture identity | 401 | 401 | 401 |
| Alice, own order, unchanged key payload | 200 | 200, same ID | 200 |
| Alice, own key but different SKU/quantity | n/a | 409, unchanged state | n/a |
| Bob, Alice's order / same key in Bob scope | 404 | Independent request under Bob's scope | 404 |
| Alice, already cancelled order | 200 cancelled | 200 cancelled | 200 cancelled; no stock change |

## 3. Test pyramid and data strategy

Most assertions are against real HTTP and independent SQL, because protocol and
business invariants are less expensive and more diagnostic than browser-only
checks. Browser checks target end-to-end paths, feedback, keyboard operation and
cross-client races. Do not replicate every malformed JSON case through UI.
Test-side expected catalog values are separate from application seeds; a
fixture change should fail the oracle rather than merely changing test input.

The concurrent tests use a barrier to start two independent HTTP clients.
Assertions examine both statuses and committed database state, not timing or
client-side promise ordering. The fault-injection case places a temporary
SQLite BEFORE INSERT trigger on the database so the second write fails after
stock modification; it tests real rollback without stubbing repository logic.
After clearing the injected failure, the same request key succeeds.

## 4. Entry, exit and diagnostics

Entry: pinned test dependencies installed, browser executable available, clean
disposable fixture, no external network needed by tests. The CI job executes
all cases including UI, and separate helper/SQL tests run independently.

Exit (local lab only):

- All collected cases pass; any error, failure or skip is NO-GO.
- Every defined requirement has ≥1 passing case, no unknown requirement ID.
- JUnit report is valid and nonempty.
- Deterministic helper/SQL job succeeds, including expected query results.
- The bounded local performance probe has zero invalid/non-successful reads;
  its latency measurements are observational, not a hardware-independent SLA.

A missing browser is an environment blocker and fails the full run. A public
demo outage is advisory and does not alter the local release decision.
Do not disable a failing assertion or accept several statuses merely to green CI.

For diagnosis: open the case's request JSONL, correlate by X-Request-ID,
inspect the schema failure or SQL assertion, then use browser trace/console/
screenshot if applicable. Compare actual evidence with requirement rather than
assuming any tool error is a product bug.

## 5. Risk accepted or not covered

| Gap | Why it remains a gap / next step |
|---|---|
| Real identity provider, sessions, TLS, CSRF, abuse controls | Test identities demonstrate object ownership, not a production security assessment |
| Actual payments, shipping, external dependencies | Fixture has no providers; add contract fakes and controlled integration environment first |
| Browser compatibility | Chromium covered; run same critical paths on Firefox/WebKit and physical devices in an expanded matrix |
| Database engine equivalence | SQLite is real; MySQL/PostgreSQL concurrency semantics require dedicated environments |
| Stress, soak, capacity, infrastructure failure | Small local probe only; define a private workload with SLOs and monitored resources |
| Accessibility conformance | Keyboard path and old axe examples are not full WCAG verification; manual assistive technology checks required |
| Transaction crash after process termination | Current fault injection validates caught database write errors; add restart recovery tests for deployment-grade systems |

This strategy intentionally distinguishes testable evidence from future work.
