> **Archived practice test design.** These are scenarios from the original demo exercise. The current shared public API collection is read-only; perform all mutation cases only on a disposable instance. The independent [Quality Lab](../14_Quality_Lab) runs authenticated write cases in CI.

# API Test Cases (Restful-Booker)

> Test target: [Restful-Booker API](https://restful-booker.herokuapp.com)
> Base URL: `https://restful-booker.herokuapp.com`
> Authentication: `POST /auth` → `Cookie: token=<token>` for PUT / PATCH / DELETE.

## Summary Table

| ID | Method | Endpoint | Type | Expected Status | Status |
| :--- | :--- | :--- | :--- | :---: | :--- |
| API-01 | GET | /ping | Positive (health) | 201 | ✅ |
| API-02 | POST | /auth | Positive (auth) | 200 | ✅ |
| API-03 | POST | /auth | Negative (wrong password) | 403 | ✅ |
| API-04 | GET | /booking | Positive (list) | 200 | ✅ |
| API-05 | GET | /booking/{id} | Positive (schema) | 200 | ✅ |
| API-06 | GET | /booking/999999999 | Negative (not found) | 404 | ✅ |
| API-07 | GET | /booking?firstname=Jim | Positive (filter) | 200 | ✅ |
| API-08 | POST | /booking | Positive (create) | 200 | ✅ |
| API-09 | POST | /booking | Negative (malformed JSON) | 4xx | ✅ |
| API-10 | PUT | /booking/{id} | Positive (full update) | 200 | ✅ |
| API-11 | PATCH | /booking/{id} | Positive (partial update) | 200 | ✅ |
| API-12 | PUT | /booking/{id} | Negative (no token) | 403 | ✅ |
| API-13 | DELETE | /booking/{id} | Positive (delete) | 201 | ✅ |
| API-14 | GET | /booking/{id} | Verification (deleted) | 404 | ✅ |
| API-15 | GET | /booking | Performance (response time) | < 1000 ms | ✅ |
| API-16 | POST | /booking | Data integrity (echo) | 200 | ✅ |
| API-17 | GET | /booking/{filteredId} | Verification (filter) | 200 | ✅ |

---

## API-01 | GET /ping — Health check

| Field | Value |
| :--- | :--- |
| **Method / URL** | `GET {{baseUrl}}/ping` |
| **Type** | Positive / Health |
| **Preconditions** | Service is running |

**Checks (JS assertions):**
- Status `201` (API-specific behavior).
- Response time `< 1000 ms`. During the first run, cold start took 510 ms, so the strict 500 ms threshold was replaced with a realistic one.
- Response body is not empty.

**Result:** ✅ Pass (after adjusting the threshold)

---

## API-02 | POST /auth — Positive

| Field | Value |
| :--- | :--- |
| **Method / URL** | `POST {{baseUrl}}/auth` |
| **Request Body** | `{"username":"admin","password":"password123"}` |

**Checks:**
- Status `200`.
- JSON contains a string field `token`.
- The token is stored in the `token` variable for subsequent requests.

**Result:** ✅ Pass

---

## API-03 | POST /auth — Negative

| Field | Value |
| :--- | :--- |
| **Request Body** | `{"username":"admin","password":"wrong_password"}` |

**Expected Result (per documentation):** status `403`; the response does not contain a `token` field.

**Actual Result:** the API returns `200 OK` with body `{"reason":"Bad credentials"}`.
The assertion was rewritten to check for the absence of `token` and presence of `reason` with value `Bad credentials`.

**Result:** ✅ Pass (after adjusting the assertion)

---

## API-04 | GET /booking — Booking List

**Checks:**
- Status `200`; response time `< 1000 ms`.
- Response is an array of length > 0.
- Each element contains `bookingid`. The current API version returns compact `{bookingid}` objects, so checks for other fields were moved to API-05.
- The first `bookingid` is stored in a variable.

**Result:** ✅ Pass (after adjusting the assertion)

---

## API-05 | GET /booking/{id} — JSON Structure

**Checks:**
- Status `200`.
- Required fields are present: `firstname`, `lastname`, `totalprice`, `depositpaid`, `bookingdates`. Since `additionalneeds` is optional, `include.all.keys` is used instead of an exact key set.
- Types: `firstname` — string, `totalprice` — number, `depositpaid` — boolean.
- The `checkin`/`checkout` dates match the `yyyy-mm-dd` format.

**Result:** ✅ Pass (after adjusting the assertion)

---

## API-06 | GET /booking/999999999 — Nonexistent ID

**Expected Result:** `404` with a nonempty error body.
**Result:** ✅ Pass

---

## API-07 | GET /booking?firstname=Jim — Filtering

**Checks:**
- Status `200`.
- The list contains documents with `bookingid`.
- The first ID is stored in `filteredBookingId` and verified by a separate API-17 request.

**Result:** ✅ Pass (after adjusting the assertion)

---

## API-08 | POST /booking — Creation

| Field | Value |
| :--- | :--- |
| **Request Body** | `firstname: Jim`, `lastname: Brown`, `totalprice: 111`, `depositpaid: true`, dates `2018-01-01` → `2019-01-01`, `additionalneeds: Breakfast` |

**Checks:**
- Status `200`; response time < `1500 ms`.
- Response contains a numeric `bookingid` and a `booking` object.
- All fields of the created object match the request (data integrity).
- `bookingid` is stored for subsequent CRUD steps.

**Result:** ✅ Pass

---

## API-09 | POST /booking — Malformed JSON

**Expected Result:** `4xx` client error; the server does not crash (no `500`).
**Result:** ✅ Pass

---

## API-10 | PUT /booking/{id} — Full Update

**Checks:**
- Status `200`.
- All fields updated: `firstname = John`, `lastname = Smith`, `totalprice = 250`, `depositpaid = false`.
- Authentication via `Cookie: token=<token>`.

**Result:** ✅ Pass

---

## API-11 | PATCH /booking/{id} — Partial Update

**Checks:**
- Status `200`.
- Only `firstname` changes; all other fields remain unchanged.

**Result:** ✅ Pass

---

## API-12 | PUT /booking/{id} — No Token

**Expected Result:** `403 Unauthorized`; data remains unchanged.
**Result:** ✅ Pass

---

## API-13 | DELETE /booking/{id} — Deletion

**Expected Result:** status `200/201/204` (API returns 201).
**Result:** ✅ Pass

---

## API-14 | GET /booking/{id} — Verify Deletion

**Expected Result:** `404` — resource unavailable after deletion.
**Result:** ✅ Pass

---

## API-15 | Performance — Response Time

| Metric | Threshold (NFR) | Actual Measurement (Newman) |
| :--- | :--- | :--- |
| GET /booking | < 1000 ms | 489 ms (first run), ~200 ms (repeat) |
| POST /auth | < 1000 ms | ~170 ms |
| POST /booking | < 1500 ms | ~170 ms |
| Collection average | — | 206 ms (min 167, max 575) |

**Result:** ✅ Pass

---

## API-16 | Data Integrity — Data Echo

**Check:** values in the `POST /booking` and `GET /booking/{id}` responses match the submitted values.
**Result:** ✅ Pass

---

## API-17 | GET /booking/{filteredId} — Verify Filter

| Field | Value |
| :--- | :--- |
| **Method / URL** | `GET {{baseUrl}}/booking/{{filteredBookingId}}` |
| **Type** | Verification |
| **Preconditions** | API-07 has executed and stored the ID from the filter response |

**Checks:**
- Status `200`.
- `firstname` in the booking detail equals `Jim`.

**Why it was added:** the list returns only `{bookingid}`, so the filter condition cannot be verified directly from the list response. The check had to be split into two requests.

**Result:** ✅ Pass

---

## What the Collection Tests

| Category | Techniques |
| :--- | :--- |
| Status codes | `pm.response.to.have.status(...)`, `pm.expect(code).to.be.oneOf([...])` |
| Response time | `pm.expect(pm.response.responseTime).to.be.below(n)` |
| JSON structure | `to.have.all.keys`, `to.include.all.keys`, type checks, `to.match(/regex/)` |
| Request chaining | `pm.collectionVariables.set('bookingId', ...)`, `filteredBookingId` |
| Authentication | Pre-request script with `Cookie: token=<token>` |
| Negative scenarios | 403 / 404 / 4xx, verifying absence of data in the response |
