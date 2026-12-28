# Test Cases

> Application: Sauce Demo (https://www.saucedemo.com)
> Coverage: authentication, catalog, cart, checkout.
> Types: positive, negative, boundary conditions.

## Summary Table

| ID | Title | Priority | Severity | Type | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| TC-01 | Successful login | High | Critical | Functional / Positive | ✅ Pass |
| TC-02 | Login with incorrect password | High | Critical | Functional / Negative | ✅ Pass |
| TC-03 | Login by a locked user | Medium | Major | Functional / Negative | ✅ Pass |
| TC-04 | Required login form fields | Medium | Major | Functional / Negative | ✅ Pass |
| TC-05 | Username length boundary values | Low | Minor | Boundary | ⏳ Not Run |
| TC-06 | Add product to cart | High | Critical | Functional / Positive | ✅ Pass |
| TC-07 | Remove product and recalculate cart | High | Major | Functional / Positive | ✅ Pass |
| TC-08 | Sort by price (low → high) | Medium | Major | Functional / Positive | ✅ Pass |
| TC-09 | Checkout happy path | High | Critical | Functional / Positive | ✅ Pass |
| TC-10 | Checkout with an empty required field | Medium | Major | Functional / Negative | ✅ Pass |
| TC-11 | Postal code: non-numeric characters | Low | Minor | Functional / Negative | ❌ Fail (BUG-006) |
| TC-12 | Total accuracy (8% tax) | Medium | Major | Calculation | ✅ Pass |
| TC-13 | Logout | Medium | Major | Functional / Positive | ✅ Pass |
| TC-14 | Mobile responsiveness 390×844 | Medium | Major | UI / Compatibility | ✅ Pass (BUG-007 closed, BUG-010 open) |

**Legend:** Pass — passed, Fail — failed (bug filed), Blocked — blocked, Not Run — not performed.

---

## TC-01 | Successful Login

| Field | Value |
| :--- | :--- |
| **Priority** | High |
| **Severity** | Critical |
| **Type** | Functional / Positive |
| **Related Requirements** | REQ-AUTH-01: a user with valid credentials can log in |
| **Preconditions** | https://www.saucedemo.com is open; user is not authenticated |
| **Test Data** | username: `standard_user`, password: `secret_sauce` |

**Steps:**
1. Open the login page.
2. Enter `standard_user` in the Username field.
3. Enter `secret_sauce` in the Password field.
4. Click **Login**.

**Expected Result:**
- URL changes to `/inventory.html`.
- The "Products" heading is displayed.
- Cart icon and hamburger menu are visible in the header.

**Actual Result:** behavior fully matches expectations.
**Status:** ✅ Pass

---

## TC-02 | Login with Incorrect Password

| Field | Value |
| :--- | :--- |
| **Priority** | High |
| **Severity** | Critical |
| **Type** | Functional / Negative |
| **Preconditions** | Login page is open |
| **Test Data** | username: `standard_user`, password: `wrong_pass_123` |

**Steps:**
1. Enter `standard_user` in the Username field.
2. Enter `wrong_pass_123` in the Password field.
3. Click **Login**.

**Expected Result:**
- An error appears below the form:
  `Epic sadface: Username and password do not match any user in this service`.
- URL does not change; the user remains on the login page.
- The password is not retained after the error (or is cleared/retained according to the requirements).

**Actual Result:** error is displayed; no navigation occurs.
**Status:** ✅ Pass

---

## TC-03 | Login by a Locked User

| Field | Value |
| :--- | :--- |
| **Priority** | Medium |
| **Severity** | Major |
| **Type** | Functional / Negative |
| **Preconditions** | Login page is open |
| **Test Data** | username: `locked_out_user`, password: `secret_sauce` |

**Steps:**
1. Enter `locked_out_user` in the Username field.
2. Enter `secret_sauce` in the Password field.
3. Click **Login**.

**Expected Result:**
- Error: `Epic sadface: Sorry, this user has been locked out.`
- Access to the catalog is denied.

**Actual Result:** matches expectations.
**Status:** ✅ Pass

---

## TC-04 | Required Login Form Fields

| Field | Value |
| :--- | :--- |
| **Priority** | Medium |
| **Severity** | Major |
| **Type** | Functional / Negative |
| **Preconditions** | Login page is open |

**Steps:**
1. Click **Login** without filling the fields.
2. Record the error message.

**Expected Result:**
- Error: `Epic sadface: Username is required`.

**Additional Check (Extension):**
- Enter only the username → `Password is required` error.
- Enter only the password → `Username is required` error.

**Status:** ✅ Pass

---

## TC-05 | Username Length Boundary Values

| Field | Value |
| :--- | :--- |
| **Priority** | Low |
| **Severity** | Minor |
| **Type** | Boundary Value Analysis |
| **Preconditions** | Login page is open |

**Steps:**
1. Check a username of 1 character.
2. Check a username of 100 characters.
3. Check a username of 254 characters.
4. Check a username of 255 characters (overflow).
5. In each case, enter the correct password and click **Login**.

**Expected Result:**
- Values within the boundaries are accepted and processed without error.
- On overflow (255+), the application does not crash; the value is correctly truncated or a validation error is displayed.
- No unhandled exceptions appear in the console.

**Status:** ⏳ Not Run (username length requirements need clarification)

---

## TC-06 | Add Product to Cart

| Field | Value |
| :--- | :--- |
| **Priority** | High |
| **Severity** | Critical |
| **Type** | Functional / Positive |
| **Preconditions** | `standard_user` is authenticated; `/inventory.html` is open |
| **Test Data** | Product: Sauce Labs Backpack ($29.99) |

**Steps:**
1. Click **Add to cart** on the "Sauce Labs Backpack" product card.
2. Check the badge on the cart icon.
3. Check the product button state.

**Expected Result:**
- The cart badge shows "1".
- The button changes to **Remove**.
- The product name and price remain unchanged.

**Status:** ✅ Pass

---

## TC-07 | Remove Product and Recalculate Cart

| Field | Value |
| :--- | :--- |
| **Priority** | High |
| **Severity** | Major |
| **Type** | Functional / Positive |
| **Preconditions** | 2 products in the cart (Backpack $29.99 and Bike Light $9.99) |

**Steps:**
1. Open the cart (`/cart.html`).
2. Click **Remove** beside "Sauce Labs Backpack".
3. Check cart contents and badge.

**Expected Result:**
- Only "Sauce Labs Bike Light" remains in the cart.
- The badge shows "1".
- The total and cart contents match the remaining product.

**Actual Result:** item is removed; data updates.
**Status:** ✅ Pass

---

## TC-08 | Sort by Price (low → high)

| Field | Value |
| :--- | :--- |
| **Priority** | Medium |
| **Severity** | Major |
| **Type** | Functional / Positive |
| **Preconditions** | `standard_user` is authenticated; catalog is open |

**Steps:**
1. Select **Price (low to high)** in the sorting selector.
2. Record the order of prices on the page.

**Expected Result:**
- Prices are in ascending order: 7.99, 9.99, 15.99, 15.99, 29.99, 49.99.
- Sorting is applied immediately, without reloading the page.

**Status:** ✅ Pass

---

## TC-09 | Checkout Happy Path

| Field | Value |
| :--- | :--- |
| **Priority** | High |
| **Severity** | Critical |
| **Type** | End-to-end / Positive |
| **Preconditions** | Sauce Labs Backpack ($29.99) in the cart |
| **Test Data** | First Name: `Ivan`, Last Name: `Petrov`, Postal Code: `101000` |

**Steps:**
1. Open the cart and click **Checkout**.
2. Complete the form and click **Continue**.
3. Check order contents and total on the overview page.
4. Click **Finish**.

**Expected Result:**
- The `Checkout: Complete!` screen opens with the heading **Thank you for your order!**.
- URL is `/checkout-complete.html`.
- Cart is cleared.

**Status:** ✅ Pass

---

## TC-10 | Checkout with an Empty Required Field

| Field | Value |
| :--- | :--- |
| **Priority** | Medium |
| **Severity** | Major |
| **Type** | Functional / Negative |
| **Preconditions** | An item is in the cart; checkout step 1 is open |

**Steps:**
1. Leave First Name empty.
2. Complete Last Name and Postal Code.
3. Click **Continue**.

**Expected Result:**
- Error: `Error: First Name is required`.
- No navigation to the next step; entered data is retained.

**Status:** ✅ Pass

---

## TC-11 | Postal Code: Non-Numeric Characters

| Field | Value |
| :--- | :--- |
| **Priority** | Low |
| **Severity** | Minor |
| **Type** | Functional / Negative |
| **Preconditions** | An item is in the cart; checkout step 1 is open |

**Steps:**
1. Complete First Name and Last Name with valid values.
2. Enter `abc` in Postal Code.
3. Click **Continue**.

**Expected Result:**
- Validation error: the postal code must contain only digits.

**Actual Result:** ❌ the form accepts letters and continues checkout.
Defect filed: **BUG-006** in `02_Bug_Reports/Bug_Reports.md`.

**Status:** ❌ Fail

---

## TC-12 | Total Accuracy (8% Tax)

| Field | Value |
| :--- | :--- |
| **Priority** | Medium |
| **Severity** | Major |
| **Type** | Calculation |
| **Preconditions** | Sauce Labs Backpack ($29.99) in the cart |
| **Expected Calculations** | Item total = 29.99; Tax 8% = 2.40; Total ≈ 32.39 |

**Steps:**
1. Navigate to checkout step 2.
2. Record values: `Item total`, `Tax`, `Total`.

**Expected Result:**
- `Item total` = $29.99.
- `Tax` = $2.40.
- `Total` = $32.39.
- `Total = Item total + Tax` with correct rounding to cents.

**Status:** ✅ Pass

---

## TC-13 | Logout

| Field | Value |
| :--- | :--- |
| **Priority** | Medium |
| **Severity** | Major |
| **Type** | Functional / Positive |
| **Preconditions** | `standard_user` is authenticated; catalog is open |

**Steps:**
1. Open the hamburger menu.
2. Select **Logout**.
3. Click the browser's "Back" button.

**Expected Result:**
- Navigation returns to the login page.
- The "Back" button does not return to the catalog (session ended).

**Status:** ✅ Pass

---

## TC-14 | Mobile Responsiveness 390×844

| Field | Value |
| :--- | :--- |
| **Priority** | Medium |
| **Severity** | Major |
| **Type** | UI / Compatibility |
| **Preconditions** | iPhone 12/13 emulation (390×844); `standard_user` is authenticated |

**Steps:**
1. Open the catalog in a mobile viewport.
2. Check the placement of buttons, text, and images.
3. Open the cart and checkout steps.

**Expected Result:**
- No horizontal scrolling.
- No overlapping elements; "Add to cart" buttons are tappable.

**Actual Result:**
- No horizontal scrolling on 4 profiles (`scrollWidth == innerWidth`).
- The name and button do not overlap: vertical intersection −167…−187 px.
  The original finding was not confirmed; **BUG-007 closed as Not a Bug**.
- Tap scenarios and full mobile checkout pass: `12_Mobile_Testing/test_mobile.py`.
- Another problem was found: touch target sizing (**BUG-010**).

**Status:** ✅ Pass (with separate defect BUG-010)

---

## Requirements Coverage Matrix

| Requirement | TC | Status |
| :--- | :--- | :--- |
| REQ-AUTH-01 · Valid user login | TC-01 | ✅ |
| REQ-AUTH-02 · Reject invalid credentials | TC-02, TC-04 | ✅ |
| REQ-AUTH-03 · Account lockout | TC-03 | ✅ |
| REQ-CART-01 · Add/remove products | TC-06, TC-07 | ✅ |
| REQ-CAT-01 · Catalog sorting | TC-08 | ✅ |
| REQ-CHK-01 · Checkout | TC-09, TC-12 | ✅ |
| REQ-CHK-02 · Form validation | TC-10, TC-11 | ⚠️ (BUG-006) |
| REQ-SEC-01 · Session termination | TC-13 | ✅ |
| REQ-UI-01 · Responsiveness | TC-14 | ✅ (BUG-007 closed, BUG-010 open) |
