# Traceability Matrix

> **Historical practice artifact.** Results describe the original demo exercise; they are not current release evidence. See the [deterministic Quality Lab](../14_Quality_Lab) for current automated checks.

> Connects requirements, manual test cases, defects, automated tests, API tests, and SQL checks.
> Provides a quick answer to the question: what covers this requirement, and what is wrong with it?

## 1. Main Matrix

| Requirement | Test Case | TC Status | Defect | Automated Test | API Test | SQL Check |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| REQ-AUTH-01 · valid user login | TC-01 | ✅ Pass | — | `test_login_with_valid_credentials` | API-02 | — |
| REQ-AUTH-02 · reject invalid credentials | TC-02, TC-04 | ✅ Pass | BUG-002 closed (Not a Bug) | `test_login_with_invalid_password`, `test_login_validation_matrix` | API-03 | — |
| REQ-AUTH-03 · account lockout | TC-03 | ✅ Pass | — | `test_login_locked_out_user` | — | `customers.is_blocked` (7.6) |
| REQ-AUTH-04 · session termination | TC-13 | ✅ Pass | — | `test_logout` | API-12 (403 without token) | — |
| REQ-CAT-01 · catalog display | TC-06 (partial) | ✅ Pass | — | `test_inventory_loads` | API-04 | `products.is_active` (1.1) |
| REQ-CAT-02 · sorting | TC-08 | ✅ Pass | BUG-005 (problem_user) | `test_sort_by_price_low_to_high` | — | — |
| REQ-CART-01 · add/remove | TC-06, TC-07 | ✅ Pass | BUG-001 closed (Not a Bug) | `test_add_to_cart_updates_badge`, `test_remove_item_from_cart` | — | `order_items` (2.2) |
| REQ-CHK-01 · order checkout | TC-09 | ✅ Pass | — | `test_checkout_happy_path` | API-08, API-10 | `orders` (2.1) |
| REQ-CHK-02 · form validation | TC-10, TC-11 | ❌ Fail / ✅ | BUG-006 | `test_checkout_required_fields` | API-09 | — |
| REQ-CHK-03 · total and tax calculation | TC-12 | ✅ Pass | BUG-001 closed; screenshot $10.79 | `test_total_calculation` | API-16 | 3.3, 7.1 |
| REQ-UI-01 · responsiveness | TC-14, M-01…M-06 | ✅ Pass | BUG-007 closed, BUG-010 open | `12_Mobile_Testing/test_mobile.py` (4 profiles) | — | — |
| REQ-UI-02 · accessibility | UI-06 (checklist) | ✅ Pass | BUG-009 closed | `test_menu_button_touch_target` (xfail) | — | — |
| REQ-DATA-01 · data integrity | — | — | BUG-006 (BUG-001 closed) | — | API-05, API-17 | 6.2, 7.1–7.3 |
| REQ-PERF-01 · response time | — | — | BUG-008 | — | API-15 | — |
| REQ-API-01 · token authentication | — | — | — | — | API-02, API-12 | — |
| REQ-API-02 · booking CRUD | — | — | — | — | API-08…API-14 | — |

## 2. Requirements Coverage

| Category | Total Requirements | Covered by Test Case | Covered by Automation | Has Defect |
| :--- | :---: | :---: | :---: | :---: |
| Authorization | 4 | 4 | 4 | 1 |
| Catalog | 2 | 2 | 2 | 1 |
| Cart | 1 | 1 | 1 | 1 |
| Checkout | 3 | 3 | 3 | 2 |
| UI / accessibility / mobile | 2 | 2 (checklist) | 8 parametrized | 3 (2 closed) |
| Data | 1 | 0 | 0 | 2 |
| Performance | 1 | 0 | 0 | 1 |
| API | 2 | 0 | 0 | 0 |

## 3. Coverage Gaps

| Gap | Cause | Action |
| :--- | :--- | :--- |
| TC-05 — login length boundaries | No maximum-length requirement | Clarify with analyst, add BVA test |
| Network profiles 2G/3G/offline | Not applied in the run | Enable throttling in Playwright / Appium |
| Locale `ru-RU` and iPad mini | Not run | Add profile to the matrix and rerun |
| REQ-DATA-01 in UI | No UI-to-database comparison scenario | Add order total check against SQL query 7.1 |
| REQ-PERF-01 | BUG-008 reproduces only for a special test user | Add negative test with a mocked slow response |

## 4. Reading the Matrix

- ✅ Pass — the requirement is checked; no defects.
- ❌ Fail — a defect is found and a bug report filed (may be closed as Not a Bug after verification).
- ⚠️ Blocked — cannot be checked due to another defect.
- A dash means the requirement is checked through another form of testing (API/SQL/performance).

> The purpose is not reporting for its own sake: the matrix shows where testing misses a requirement. Five such gaps are explicitly listed above.
