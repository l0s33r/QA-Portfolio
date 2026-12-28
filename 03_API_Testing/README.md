# API Testing — Guide

## Files

| File | Purpose |
| :--- | :--- |
| `Demo_API.postman_collection.json` | Request collection with JS assertions and variables |
| `Demo_API.postman_environment.json` | Environment with base URL and variables |
| `API_Test_Cases.md` | Test case descriptions and results |

System under test: **Restful-Booker API** — https://restful-booker.herokuapp.com

## Import into Postman

1. Open Postman → **Import** → **Upload Files**.
2. Select both JSON files in this folder.
3. Select the **Restful-Booker QA** environment in the upper-right corner.
4. Open the **Restful-Booker API — QA Portfolio** collection.

## Execution Order

Requests are grouped into four folders; run them in order:

1. **01. Health & Auth** — `GET /ping`, `POST /auth` (stores `token`).
2. **02. Bookings — Read** — retrieve the list and a specific booking (stores `bookingId`).
3. **03. Bookings — Create** — create a booking (updates `bookingId`).
4. **04. Bookings — Update & Delete** — PUT / PATCH / DELETE and deletion verification.

> Important: `POST /auth` must run before PUT/PATCH/DELETE because it populates the `token` variable.

## Run from the Terminal (Newman)

```bash
# Install Newman
npm install -g newman

# Run the collection with the environment
newman run Demo_API.postman_collection.json \
  -e Demo_API.postman_environment.json \
  --reporters cli,json \
  --reporter-json-export results.json

# With time limits and report output
newman run Demo_API.postman_collection.json \
  -e Demo_API.postman_environment.json \
  --delay-request 200 \
  --timeout-script 5000
```

## Actual Newman Run

First run: **31 assertion, 5 failed**. Second run (after fixes): **32 assertions, 0 failed**.
Both run logs: `artifacts/newman-first-run.log` and `artifacts/newman-run.log`.

```
┌─────────────────────────┬────────────────────┬────────────────────┐
│                         │            executed │             failed │
├─────────────────────────┼────────────────────┼────────────────────┤
│              iterations │                  1 │                  0 │
│                requests │                 15 │                  0 │
│            test-scripts │                 15 │                  0 │
│      prerequest-scripts │                  3 │                  0 │
│              assertions │                 32 │                  0 │
└─────────────────────────┴────────────────────┴────────────────────┘
average response time: 206ms [min: 167ms, max: 575ms]
```

## Discrepancies with the Expected Contract (Found in the First Run)

| Expected | Actual | Resolution |
| :--- | :--- | :--- |
| `/ping` < 500 ms | 510 ms — first request after a cold start | Threshold set to 1000 ms; 500 ms remains a target rather than a hard limit |
| `POST /auth` with an incorrect password → 403 | 200 + `{"reason":"Bad credentials"}` | Check that `token` is absent and `reason` is present, without checking the status |
| `GET /booking` → objects containing fields | Array of short objects `{bookingid}` | Check the IDs in the list and the structure in a detail request |
| `GET /booking/{id}` → exactly six keys | `additionalneeds` may be absent | Replaced `have.all.keys` with `include.all.keys` |
| Filter `?firstname=Jim` → names in the response | IDs only | Added a separate request that takes an ID from the filter and verifies the name in the detail response |

This illustrates why assertions must reflect the actual API contract rather than an idealized version of the documentation. All fixes are incorporated into the collection, so the second run succeeds.

## What the Collection Demonstrates

- Status code, response time, and JSON structure checks.
- Positive and negative scenarios (403, 404, malformed JSON).
- Passing data between requests through variables (`bookingId`, `token`).
- Authentication via `Cookie` and pre-request scripts.
- Data integrity checks (echoed created object).
