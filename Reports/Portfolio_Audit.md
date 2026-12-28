# Portfolio engineering audit — regression findings and decisions

The goal of this review is to increase the credibility of the QA evidence, not
to increase test counts or award a job title. Existing examples remain archived;
new deterministic tests make the highest-risk checks independently repeatable.

| Finding | Risk | Change | Verification |
|---|---|---|---|
| Public Postman writes resolved to booking ID 1 in the archived log; environment bookingId had higher precedence than the collection variable | Shared fixtures may be corrupted and a CRUD pass may describe someone else's booking | Public collection now GET-only; no mutable identifier variables. Write scenarios moved to isolated lab | Helper test verifies request methods, no body or sendRequest, and single allowed environment variable |
| SQL runner checked syntax/error only | Query could succeed while wrong rows or amounts were returned | 26 explicit seeded result oracles; executable returns nonzero on mismatches | Mutation regression alters one known mismatch, introduces another; queries execute but expected-result check fails |
| Generated SQL product inserts omitted non-null category_id and collided with original IDs | Fixture setup failed or overwrote existing data | Namespaced synthetic IDs 1001+, category foreign key, quote-safe SQL literals | Helper test executes generated inserts into the real seeded SQLite schema and checks counts/FKs |
| Historical dashboard hard-coded all-pass bars, fixed date and default zeros | Reader may confuse missing data or failure with success | Derive counts, percentages and provenance from actual files; unknown remains unavailable | Helper regression feeds 8/10 UI and 7/10 API, confirms 80%/70%; missing evidence has no fake percentages |
| Mobile known-issue xfail matched arbitrary errors; overlap check considered only vertical intersection | Locator or environment failure could be silently expected; separated rectangles could false-fail | Narrow xfail to observed size-specific exception, require real measured sidebar links, check both axes | Source review and scheduled external suite; current deterministic gate not dependent on the public mobile demo |
| Public demo performance instructions could encourage load or writes on a shared service | External systems or other test users may be affected | Locust target restricted to private loopback; bounded local read-only probe added | Probe uses an automatically created loopback target, capped request/workers, validated responses |

The [Quality Lab](../14_Quality_Lab) addresses the key missing middle-level
capabilities (contract-negative cases, data invariants, authorization, idempotency,
concurrent stock mutation, real rollback, browser/API/DB agreement and CI evidence).
The workflow's current outcome is the authoritative execution result; no unverified
"middle+" label or commercial experience is claimed.
