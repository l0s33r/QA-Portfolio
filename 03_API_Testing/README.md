# Public REST API smoke (Postman / Newman)

The current collection is intentionally **read-only**. Restful-Booker is a shared public
demo; its records may belong to another tester and may reset between runs.
It is an availability and response-shape check, not a release gate.

Import the collection and environment in Postman, or run:

~~~bash
npx --yes newman@6 run Demo_API.postman_collection.json -e Demo_API.postman_environment.json
~~~

| Request | Purpose |
|---|---|
| GET /ping | Health endpoint status, body |
| GET /booking | Array contract, integer identifiers, empty list allowed |
| GET /booking/999999999 | Expected unallocated sample ID — 404; drift is an environment issue |
| GET /booking?firstname=… | Filtered response shape, empty list allowed |

The smoke makes no assumptions about other testers' individual bookings or latency SLAs.
It never creates, modifies or deletes a shared record. Set the base URL explicitly to use a local instance.

## Regression found in the original collection

During review, the archived [Newman final log](artifacts/newman-run.log) showed
write/delete requests resolving to booking ID 1. The previous environment supplied
a variable named bookingId, and that scope had precedence over the collection value
set by the create request. A superficially successful CRUD flow could therefore act
on a record it did not own.

**Resolution:** remove write operations completely from the public collection,
remove stale environment variables, and exercise the actual write contract in
the isolated [Quality Lab](../14_Quality_Lab) with per-test databases,
auth/ownership, idempotency, concurrency, post-state SQL checks and a strict response schema.

The historical first/final logs remain evidence of earlier learning, not proof that
the current read-only collection executed 15 requests or that public mutation was safe.
See [historical API test cases](API_Test_Cases.md) for those original scenarios;
the current runnable public suite is limited to four read-only requests.

The scheduled/manual [Public Demo Checks](../.github/workflows/automation-ci.yml)
publish the actual latest Newman reports. External service downtime is separated from
the deterministic local release gate.
