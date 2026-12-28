# Web Application Testing Checklist (Demo Store)

> Demo application: [Sauce Demo](https://www.saucedemo.com), an online store
> with authentication, a catalog, a shopping cart, and checkout.

## Metadata

| Parameter | Value |
| :--- | :--- |
| **Application** | Sauce Demo (https://www.saucedemo.com) |
| **Version / Build** | 1.0.0 (Sauce Labs Demo) |
| **Environments** | Windows 11 · macOS 14 · Android 14 · iOS 17 |
| **Browsers** | Chrome 120+, Firefox 121+, Safari 17, Edge 120 |
| **Devices** | Desktop 1920×1080 / 1366×768; Mobile 390×844 (iPhone 12/13) |
| **Test Type** | Smoke, Functional, UI/UX, Regression (selective) |
| **Author** | QA Engineer |
| **Date** | 30.11.2026 |
| **Status** | In Progress |

## Legend

| Symbol | Meaning |
| :--- | :--- |
| ✅ Pass | Check passed |
| ❌ Fail | Check failed (bug filed in `02_Bug_Reports`) |
| ⚠️ Blocked | Check blocked |
| ⏳ Not Run | Check not performed |

---

## 1. Smoke Tests (Critical Path)

| ID | Steps | Expected Result | Status |
| :--- | :--- | :--- | :--- |
| SM-01 | Open https://www.saucedemo.com | Login page loads and the form is displayed | ✅ |
| SM-02 | Log in as `standard_user / secret_sauce` | Navigate to `/inventory.html`; "Products" heading is visible | ✅ |
| SM-03 | Add an item to the cart from the catalog | Cart icon displays badge "1" | ✅ |
| SM-04 | Go to the cart and click "Checkout" | Checkout page opens | ✅ |
| SM-05 | Complete the form (first name, last name, postal code) and click "Continue" | Order overview opens with items | ✅ |
| SM-06 | Click "Finish" | "Thank you for your order!" screen is displayed | ✅ |
| SM-07 | Log out via menu ("Logout") | Return to the login page; session ends | ✅ |

**Smoke result:** 7/7 ✅ — the critical path works.

---

## 2. Authentication

| ID | Check | Steps | Expected Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| LG-01 | Successful login (valid credentials) | `standard_user` + correct password | Navigate to `/inventory.html` | ✅ |
| LG-02 | Incorrect password | Valid username + incorrect password | "Username and password do not match…" error; user remains on the login page | ✅ |
| LG-03 | Locked user | `locked_out_user / secret_sauce` | "Sorry, this user has been locked out." error | ✅ |
| LG-04 | Empty fields | Click "Login" without entering anything | "Username is required" error | ✅ |
| LG-05 | Empty password | Enter username and leave password empty | "Password is required" error | ✅ |
| LG-06 | Password case sensitivity | `standard_user` + `SECRET_SAUCE` | "Username and password do not match…" error | ✅ |
| LG-07 | Extra whitespace | Username with leading/trailing whitespace | Error (whitespace is not trimmed) — questionable behavior | ⚠️ |
| LG-08 | XSS/SQL injection (basic) | Enter `<script>alert(1)</script>` into the fields | Input is interpreted as text; scripts are not executed | ✅ |
| LG-09 | Logout | Select "Logout" in the menu | Session ends; Back button does not return to the catalog | ✅ |
| LG-10 | Incorrect username + correct password | `wrong_user / secret_sauce` | "Username and password do not match…" error | ✅ |

---

## 3. Catalog / Inventory

| ID | Check | Steps | Expected Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| CT-01 | Product display | Log in and open the catalog | 6 product cards: name, description, price, image, button | ✅ |
| CT-02 | Image loading | Check each image | All images loaded (naturalWidth > 0) | ✅ |
| CT-03 | Add to cart | Click "Add to cart" for a product | Badge "1"; button changes to "Remove" | ✅ |
| CT-04 | Remove from cart | Click "Remove" | Badge disappears; button changes back to "Add to cart" | ✅ |
| CT-05 | Sort A→Z (default) | Open the catalog | Products are sorted alphabetically by name | ✅ |
| CT-06 | Sort Z→A | Select this option | Products are sorted in reverse order | ✅ |
| CT-07 | Sort by price (low→high) | Select "Price (low to high)" | Prices in ascending order | ✅ |
| CT-08 | Sort by price (high→low) | Select "Price (high to low)" | Prices in descending order | ✅ |
| CT-09 | Product detail | Click the product name | Product page opens; data matches the catalog | ✅ |
| CT-10 | "Back to products" button | Click "Back" from the product page | Return to the catalog | ✅ |
| CT-11 | Hamburger menu | Open the menu | Options: All Items, About, Logout, Reset App State | ✅ |
| CT-12 | Reset App State | Add products, click "Reset App State" | Cart clears; catalog returns to its initial state | ✅ |

---

## 4. Cart

| ID | Check | Steps | Expected Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| CR-01 | Empty cart | Open the cart without any products | "Your cart is empty" (no items); Checkout button is present | ✅ |
| CR-02 | Multiple products | Add 2–3 products | Cart contains all added items; badge equals quantity | ✅ |
| CR-03 | Remove and recalculate | Remove one item from the cart | Item disappears; quantity and contents update | ✅ |
| CR-04 | Continue shopping | Click "Continue Shopping" | Return to the catalog; cart is preserved | ✅ |
| CR-05 | Checkout button | Click "Checkout" with products in the cart | Navigate to checkout step 1 | ✅ |

---

## 5. Checkout

| ID | Check | Steps | Expected Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| CH-01 | Happy path | Complete all fields, "Continue" → "Finish" | "Thank you for your order!"; order complete | ✅ |
| CH-02 | Empty first name | Leave First Name empty | "Error: First Name is required" | ✅ |
| CH-03 | Empty last name | Leave Last Name empty | "Error: Last Name is required" | ✅ |
| CH-04 | Empty postal code | Leave Postal Code empty | "Error: Postal Code is required" | ✅ |
| CH-05 | Non-numeric postal code | Enter `abc` in Postal Code | ⚠️ Form accepts letters — potential bug (see BUG-006) | ❌ |
| CH-06 | Total accuracy | Add a $29.99 product and check Total | Total = price + 8% tax ≈ $32.39 | ✅ |
| CH-07 | Pre-tax subtotal | Check Item total | Equals the sum of product prices before tax | ✅ |
| CH-08 | Cancel checkout | Click "Cancel" at step 2 | Return to cart without losing products | ✅ |
| CH-09 | "Back" button at step 1 | Click "Back" | Return to cart | ✅ |
| CH-10 | Repeat order | Complete the order and reopen the catalog | Cart is cleared; another order can be placed | ✅ |

---

## 6. UI/UX and Responsiveness

| ID | Check | Expected Result | Status |
| :--- | :--- | :--- | :--- |
| UI-01 | Desktop layout 1920×1080 | No overlap; elements in their expected positions | ✅ |
| UI-02 | Desktop layout 1366×768 | No horizontal scrolling; content is readable | ✅ |
| UI-03 | Mobile 390×844 (iPhone 12/13) | Mobile layout without overlaps; buttons can be tapped | ✅ (see `12_Mobile_Testing`) |
| UI-04 | Touch targets ≥ 44×44 px | Buttons and links are large enough | ✅ |
| UI-05 | Text contrast | Text is readable against the background (contrast ≥ 4.5:1 for text) | ✅ |
| UI-06 | Image ALT text | Product images have meaningful ALT text | ✅ (verified using axe-core, see `11_Accessibility`) |
| UI-07 | Link/button states | Hover/focus/disabled states are distinguishable | ✅ |
| UI-08 | Error messages | Errors are visible, clear, and do not flicker | ✅ |
| UI-09 | Fonts and sizes | No clipped text; body text ≥ 14px | ✅ |

---

## 7. Boundary Values

| ID | Parameter | Values | Expected Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| BV-01 | Username field — min | 1 character | Field accepts value (boundary is undocumented) | ✅ |
| BV-02 | Username field — max | 254 characters | Field accepts value without error | ✅ |
| BV-03 | Username field — overflow | 255+ characters | Application does not crash; error/truncation | ⚠️ |
| BV-04 | Product quantity | 0 / 1 / many in cart | Cart badge is accurate (0 → badge hidden) | ✅ |
| BV-05 | Product price | $0.01 (minimum nonzero) | Total is calculated correctly | ⏳ |
| BV-06 | Tax 8% | Fractional total (e.g. $29.99 → $32.39) | Rounding to cents is correct | ✅ |
| BV-07 | Postal code | Empty / numeric / non-numeric | Empty — error; non-numeric — requirements question (BUG-006) | ❌ |

---

## 8. Compatibility and Security (Basic)

| ID | Check | Expected Result | Status |
| :--- | :--- | :--- | :--- |
| CB-01 | HTTPS | Application is accessible only over HTTPS | ✅ |
| CB-02 | Redirect HTTP → HTTPS | Visiting http:// redirects to https:// | ✅ |
| CB-03 | Cross-browser (Chrome/Firefox/Edge) | Main scenarios work consistently | ⏳ |
| CB-04 | Search input without special characters | No special characters — the application has no search field | ⏳ |
| CB-05 | Password masking | Password is displayed as dots (type=password) | ✅ |
| CB-06 | Session after reload | Session is preserved after F5 in the catalog | ✅ |

---

## Test Run Results

| Category | Pass | Fail | Blocked | Not Run |
| :--- | :---: | :---: | :---: | :---: |
| Smoke | 7 | 0 | 0 | 0 |
| Authentication | 9 | 0 | 1 | 0 |
| Catalog | 12 | 0 | 0 | 0 |
| Cart | 5 | 0 | 0 | 0 |
| Checkout | 9 | 1 | 0 | 0 |
| UI/UX | 9 | 0 | 0 | 0 |
| Boundary | 4 | 1 | 1 | 1 |
| Compatibility | 4 | 0 | 0 | 2 |
| **Total** | **59** | **2** | **2** | **3** |

Identified defects are documented in [`../02_Bug_Reports/Bug_Reports.md`](../02_Bug_Reports/Bug_Reports.md).
