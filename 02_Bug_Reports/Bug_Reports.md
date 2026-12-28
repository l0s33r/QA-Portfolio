# Bug Reports (Jira-style)

> Examples of Jira-style defect reports: environment, steps to reproduce,
> Severity / Priority, actual and expected results, and supporting evidence.

## Legend

### Severity (technical impact)

| Level | Description |
| :--- | :--- |
| **Blocker** | Work is completely blocked; no workaround |
| **Critical** | Critical failure, loss of data/money; no workaround |
| **Major** | Significant failure of a core function; workaround available |
| **Minor** | Minor defect that does not affect the critical path |
| **Trivial** | Cosmetic issues, typos, minor UI flaws |

### Priority (order of resolution)

| Level | Description |
| :--- | :--- |
| **Highest** | Fix immediately; blocks the release |
| **High** | Fix in the current sprint |
| **Medium** | Schedule for an upcoming sprint |
| **Low** | Fix when possible |

### Severity × Priority Matrix

|  | Highest | High | Medium | Low |
| :--- | :--- | :--- | :--- | :--- |
| **Blocker** | ✅ |  |  |  |
| **Critical** | ✅ | ✅ |  |  |
| **Major** |  | ✅ | ✅ |  |
| **Minor** |  |  | ✅ | ✅ |
| **Trivial** |  |  |  | ✅ |

---

## BUG-001 | [Major / High] Suspected incorrect total recalculation — Closed, Not a Bug

| Field | Value |
| :--- | :--- |
| **Key** | BUG-001 |
| **Summary** | Suspected stale cart total after removing an item — not reproduced |
| **Issue Type** | Bug |
| **Status** | Closed |
| **Resolution** | Not a Bug |
| **Severity** | Major |
| **Priority** | High |
| **Component** | Cart / Checkout |
| **Labels** | `regression`, `calculation`, `false-positive` |
| **Environment** | Chrome 120 / Windows 11, 1920×1080, Playwright |

**Verification Steps:**
1. Reproduce the scenario "add 2 items → remove one from the cart → checkout" using `capture_evidence.py`.
2. Record the `Item total`, `Tax`, and `Total` values on the overview step.

**Expected (based on the initial hypothesis):** the item total remains $39.98, Total $43.18.

**Actual:**
- Exactly one item remains in the cart after removal: `Sauce Labs Bike Light`.
- `Item total = $9.99`, `Tax = $0.80`, `Total = $10.79` — recalculation is correct.
- A repeat run with explicit waits (`expect(...).to_have_count(2)`) produced the same result.

**Evidence:**
- `13_Evidence/artifacts/05_checkout_after_remove_1920x1080.png` — overview screen with correct totals.
- `13_Evidence/artifacts/04_cart_two_items_1920x1080.png` — state before removal.

**Conclusion:** The defect was closed as **Not a Bug**. The initial impression arose because
the values were read before SPA rendering had completed. Lesson: first wait for a stable state,
then record the actual result. The automated test `test_total_calculation` was retained as regression protection.

---

## BUG-002 | [Major / Medium] Suspected hidden login validation — Closed, Not a Bug

| Field | Value |
| :--- | :--- |
| **Key** | BUG-002 |
| **Summary** | Suspected missing login validation message — not reproduced |
| **Issue Type** | Bug |
| **Status** | Closed |
| **Resolution** | Not a Bug |
| **Severity** | Major |
| **Priority** | Medium |
| **Component** | Authorization |
| **Labels** | `validation`, `login`, `false-positive` |
| **Environment** | Chrome 120 / Windows 11, 1920×1080 |

**Verification Steps:**
1. Open the login form and click **Login** with empty fields.
2. Measure message visibility after 0, 50, 100, 300, and 1000 ms.

**Expected (based on the initial hypothesis):** the message appears for ~50 ms and disappears.

**Actual:** The message `Epic sadface: Username is required` is visible at every measurement
(0 / 50 / 100 / 300 / 1000 ms) and remains on screen.

**Evidence:**
- `13_Evidence/artifacts/02_login_validation_1920x1080.png` — the error is displayed 300 ms after the click.
- The automated test `test_login_with_empty_fields` passes consistently.

**Conclusion:** The defect was closed as **Not a Bug**. The initial observation was likely related
to the error's entrance animation at the moment of the click. The checklist now specifies that the
message must be checked after the animation completes, not at the moment of clicking.

---

## BUG-003 | [Minor / Low] Duplicate product cards in the catalog (`problem_user`)

| Field | Value |
| :--- | :--- |
| **Key** | BUG-003 |
| **Summary** | Duplicated product cards in inventory for `problem_user` |
| **Issue Type** | Bug |
| **Status** | Open |
| **Severity** | Minor |
| **Priority** | Low |
| **Component** | Catalog |
| **Labels** | `test-user`, `catalog` |
| **Environment** | Chrome 120 / Windows 11 |
| **Steps to Reproduce:** | |
| 1. Log in as `problem_user / secret_sauce`. | |
| 2. Open `/inventory.html`. | |

**Expected Result:**
- 6 unique product cards are displayed, as for `standard_user`.

**Actual Result:**
- Some products are displayed twice; the total number of cards is > 6.

**Workaround:** Use `standard_user` for the main scenarios.

---

## BUG-004 | [Minor / Low] Incorrect product images (`problem_user`)

| Field | Value |
| :--- | :--- |
| **Key** | BUG-004 |
| **Summary** | Product images do not match product names for `problem_user` |
| **Issue Type** | Bug |
| **Status** | Open |
| **Severity** | Minor |
| **Priority** | Low |
| **Component** | Catalog / UI |
| **Labels** | `test-user`, `ui`, `ui-mismatch` |
| **Environment** | Chrome 120 / Windows 11 |
| **Steps to Reproduce:** | |
| 1. Log in as `problem_user / secret_sauce`. | |
| 2. Open the catalog. | |
| 3. Compare the images with the product names. | |

**Expected Result:**
- Each image matches its product (e.g., a backpack for "Sauce Labs Backpack").

**Actual Result:**
- Some product images do not match the name or fail to load
  (`img.naturalWidth === 0`).

**Found by:** Exploratory testing (see `Test_Design_Techniques.md`, "Data/Function" heuristic).

---

## BUG-005 | [Minor / Low] Price sorting does not work (`problem_user`)

| Field | Value |
| :--- | :--- |
| **Key** | BUG-005 |
| **Summary** | Price sorting returns incorrect order for `problem_user` |
| **Issue Type** | Bug |
| **Status** | Open |
| **Severity** | Minor |
| **Priority** | Low |
| **Component** | Catalog |
| **Labels** | `test-user`, `sorting` |
| **Environment** | Chrome 120 / Windows 11 |
| **Steps to Reproduce:** | |
| 1. Log in as `problem_user / secret_sauce`. | |
| 2. Select "Price (low to high)" in the dropdown. | |
| 3. Record the price order. | |

**Expected Result:**
- Prices are sorted in ascending order.

**Actual Result:**
- The price order does not match the selected sorting option.

**Workaround:** Check sorting as `standard_user`.

---

## BUG-006 | [Major / Medium] Postal Code accepts non-numeric values

| Field | Value |
| :--- | :--- |
| **Key** | BUG-006 |
| **Summary** | Postal Code field accepts alphabetic characters |
| **Issue Type** | Bug |
| **Status** | Open |
| **Severity** | Major |
| **Priority** | Medium |
| **Component** | Checkout |
| **Labels** | `validation`, `checkout`, `data-integrity` |
| **Environment** | Chrome 120 / Windows 11 / Safari 17 / macOS 14 |
| **Steps to Reproduce:** | |
| 1. Add a product to the cart and click **Checkout**. | |
| 2. Fill in First Name = `Ivan`, Last Name = `Petrov`. | |
| 3. Enter `abc` in Postal Code. | |
| 4. Click **Continue**. | |

**Expected Result:**
- Validation error: "Postal Code must contain digits only"; progression to step 2 is blocked.

**Actual Result:**
- The form accepts the value `abc` and checkout continues. An order is created with an invalid postal code.

**Additional Info:**
- Potential impact: invalid data enters orders and analytics;
  integration with a delivery service could result in errors.
- Requirements must be clarified: is an alphanumeric format allowed (e.g., UK postcode)?

**Workaround:** None (client-side validation is missing).

**Related test cases:** TC-11.

---

## BUG-007 | [Major / Medium] Suspected overlap on mobile — Closed, Not a Bug

| Field | Value |
| :--- | :--- |
| **Key** | BUG-007 |
| **Summary** | Suspected overlap of "Add to cart" and product name — not reproduced |
| **Issue Type** | Bug |
| **Status** | Closed |
| **Resolution** | Not a Bug |
| **Severity** | Major |
| **Priority** | Medium |
| **Component** | UI / Responsive |
| **Labels** | `responsive`, `mobile`, `false-positive` |
| **Environment** | Playwright emulation: iPhone 12 (390×844), iPhone SE, Pixel 7, Galaxy S21 |

**Verification Steps:**
1. Run `12_Mobile_Testing/test_mobile.py::test_product_name_and_button_do_not_overlap`.
2. Measure the bounding boxes of the product name and button on 4 profiles.

**Expected:** The button overlaps the product name at 390 px.

**Actual:** Vertical intersection is negative on every profile
(−167 px for iPhone 12/Pixel 7, −187 px for iPhone SE/Galaxy S21). The button is positioned
below the product name, the text is fully readable, and there is no horizontal scrolling.

**Conclusion:** The defect was closed as **Not a Bug**. The actual mobile issue is the touch target
size, which is documented separately in **BUG-010**. TC-14 was unblocked and moved to Pass.

---

## BUG-008 | [Minor / Low] Excessive response time during checkout (`performance_glitch_user`)

| Field | Value |
| :--- | :--- |
| **Key** | BUG-008 |
| **Summary** | Checkout completion takes >5 seconds for `performance_glitch_user` |
| **Issue Type** | Bug |
| **Status** | Open |
| **Severity** | Minor |
| **Priority** | Low |
| **Component** | Performance |
| **Labels** | `performance`, `slow-response` |
| **Environment** | Chrome 120 / Windows 11, network: Wi-Fi 50 Mbps |
| **Steps to Reproduce:** | |
| 1. Log in as `performance_glitch_user / secret_sauce`. | |
| 2. Add a product, then proceed through **Checkout** → **Finish**. | |
| 3. Measure the time until "Thank you for your order!" appears. | |

**Expected Result:**
- The confirmation screen is displayed within ≤ 2 seconds (NFR).

**Actual Result:**
- Response time is 5–7 seconds without a loading indicator.

**Additional Info:**
- The behavior reproduces consistently for the special test user.
- For regular users, the response time is < 1 second.
- Recommendation: add a spinner and handle timeouts on the client side.

---

## BUG-009 | [Trivial / Low] Suspected missing ALT attributes — Closed, Not a Bug

| Field | Value |
| :--- | :--- |
| **Key** | BUG-009 |
| **Summary** | Suspected missing ALT text on product images — not reproduced |
| **Issue Type** | Bug |
| **Status** | Closed |
| **Resolution** | Not a Bug |
| **Severity** | Trivial |
| **Priority** | Low |
| **Component** | Accessibility |
| **Labels** | `a11y`, `wcag`, `false-positive` |
| **Environment** | Chrome 120 / Windows 11, axe-core 4.10.2 |

**Verification Steps:**
1. Run `11_Accessibility/axe_check.py` on the login and catalog pages.
2. Review the WCAG 2.1 A/AA rules in `artifacts/axe-results.json`.

**Expected:** Violation of 1.1.1 Non-text Content — images have no meaningful ALT text.

**Actual:** axe-core found no violations:
- login: 0 violations / 18 passes;
- catalog: 0 violations / 26 passes / 1 incomplete.

In the DOM, product images have attributes such as `alt="Sauce Labs Backpack"`, as does the menu button
(`alt="Open Menu"`). The initial observation was made visually and was not confirmed.

**Conclusion:** The defect was closed as **Not a Bug**. I deliberately retained this entry in the
repository to demonstrate that I close unconfirmed findings rather than just opening bugs.
The single `incomplete` result for the catalog requires manual review but is not a violation.

---

## BUG-010 | [Minor / Medium] Mobile touch targets are smaller than 44×44 px

| Field | Value |
| :--- | :--- |
| **Key** | BUG-010 |
| **Summary** | Mobile touch targets are smaller than 44x44 px |
| **Issue Type** | Bug |
| **Status** | Open |
| **Severity** | Minor |
| **Priority** | Medium |
| **Component** | UI / Mobile |
| **Labels** | `mobile`, `touch`, `wcag-2.5.5`, `ui` |
| **Environment** | Playwright emulation: iPhone 12 (390×844), iPhone SE (375×667), Pixel 7 (412×915), Galaxy S21 (360×800) |

**Steps to Reproduce:**
1. Open the catalog on any of the 4 mobile profiles (`12_Mobile_Testing/conftest.py`).
2. Measure the `getBoundingClientRect()` of interactive elements.
3. Compare the dimensions with the recommended minimum of 44×44 px.

**Expected Result:**
- All interactive elements have a touch target of at least 44×44 px.

**Actual Result:**

| Element | Size | Location |
| :--- | :--- | :--- |
| "Open Menu" button | 20×20 px | Header, all 4 profiles |
| Side menu items | 41 px high | All Items, About, Logout, Reset App State |
| "Add to cart" button | 34 px high | Every product card |

**Impact:** Difficulty tapping the target with a finger, especially on iPhone SE and Galaxy S21;
risk of accidentally tapping an adjacent element. Relevant recommendations: WCAG 2.5.5 (AAA) and Apple HIG / Material Design.

**Reproducibility:** Consistent, 4/4 profiles.
**Evidence:** `12_Mobile_Testing/artifacts/mobile-first-run.log` — 4 failed on the "Add to cart" size;
in the final run, three tests were marked as `xfail(strict=True)` with a reference to this bug.

**Recommendation:** Increase the minimum dimensions to 44×44 px (or add invisible padding
to expand the touch area) without changing the visual size of the icons.

**Related artifacts:** `12_Mobile_Testing/Mobile_Checklist.md` (M-07…M-10),
`Mobile_Test_Plan.md` (section 6).

---

## Defect Summary

| Key | Severity | Priority | Component | Status |
| :--- | :--- | :--- | :--- | :--- |
| BUG-001 | Major | High | Cart / Checkout | Closed (Not a Bug) |
| BUG-002 | Major | Medium | Authorization | Closed (Not a Bug) |
| BUG-003 | Minor | Low | Catalog | Open |
| BUG-004 | Minor | Low | Catalog / UI | Open |
| BUG-005 | Minor | Low | Catalog | Open |
| BUG-006 | Major | Medium | Checkout | Open |
| BUG-007 | Major | Medium | UI / Responsive | Closed (Not a Bug) |
| BUG-008 | Minor | Low | Performance | Open |
| BUG-009 | Trivial | Low | Accessibility | Closed (Not a Bug) |
| BUG-010 | Minor | Medium | UI / Mobile | Open |

**Total:** 10 reported findings — 6 open (1 Major, 5 Minor) and 4 closed as Not a Bug
(BUG-001, 002, 007, 009 — hypotheses disproved by measurements and screenshots).

**Release recommendation:** **Go with conditions**. There are no critical defects; the only open Major
(BUG-006 — the postal code accepts letters) requires clarification of the requirement rather than an urgent hotfix.
Before release, schedule a fix for the touch targets (BUG-010) and clarify the postal code format.

> Template for new bugs: [`Bug_Report_Template.md`](./Bug_Report_Template.md).
