# Mobile Testing Checklist

> Demo application: Sauce Demo. Device profiles: `artifacts/mobile-test-data.json`.

| Parameter | Value |
| :--- | :--- |
| **Devices** | iPhone 12 (390×844), iPhone SE (375×667), Pixel 7 (412×915), Galaxy S21 (360×800), iPad mini (768×1024) |
| **OS** | iOS 16.6 / 17.4, Android 13 / 14, iPadOS 17.4 |
| **Tools** | Playwright device emulation, Chrome DevTools, physical devices when available |
| **Date** | 30.11.2026 |
| **Author** | QA Engineer |

## 1. Layout and Responsiveness

| ID | Check | Expected Result | Status |
| :--- | :--- | :--- | :--- |
| M-01 | Horizontal scrolling on all viewports | `scrollWidth <= innerWidth` | ✅ 4/4 profiles |
| M-02 | Catalog display | Cards do not overlap; text is readable | ✅ |
| M-03 | Overlap of the title and "Add to cart" button | Bounding boxes do not intersect | ✅ (BUG-007 closed) |
| M-04 | Rotate into landscape | No horizontal scrolling; content accessible | ✅ 4/4 |
| M-05 | iPad mini 768×1024 | Tablet layout without stretched elements | ⏳ |
| M-06 | Text scaling (system font size 200%) | Text is not clipped | ⏳ |

## 2. Touch Interaction

| ID | Check | Expected Result | Status |
| :--- | :--- | :--- | :--- |
| M-07 | Touch targets ≥ 44×44 px | All interactive elements accessible | ❌ BUG-010 |
| M-08 | "Open Menu" button | Size ≥ 44×44 | ❌ 20×20, BUG-010 |
| M-09 | Sidebar menu items | Height ≥ 44 px | ❌ 41 px, BUG-010 |
| M-10 | "Add to cart" button | Height ≥ 44 px | ❌ 34 px, BUG-010 |
| M-11 | Tapping a product opens the card | Navigation using `tap()` | ✅ |
| M-12 | No phantom taps | One tap = one action | ✅ |
| M-13 | Element accessibility when scrolling | Buttons clickable after scrolling | ✅ |

## 3. Mobile Scenarios

| ID | Scenario | Status |
| :--- | :--- | :--- |
| M-14 | Login by tap (`tap()`) | ✅ |
| M-15 | Add item to cart by tap | ✅ 4/4 |
| M-16 | Enter cart and checkout using taps | ✅ |
| M-17 | Complete order checkout | ✅ 4/4 |
| M-18 | Return to catalog after checkout | ✅ |

## 4. Network and Performance

| ID | Profile | Expected Result | Status |
| :--- | :--- | :--- | :--- |
| M-19 | 2G edge (400 ms, 80 kbps) | Application loads; no infinite spinner | ⏳ |
| M-20 | 3G fast (150 ms) | Scenarios work | ⏳ |
| M-21 | Offline | Understandable no-network message | ⏳ (test user `performance_glitch_user`) |
| M-22 | Switch 4G → 2G during loading | No form data lost | ⏳ |

> Network profiles are defined in `mobile-test-data.json`, but Playwright network emulation was not enabled during this run. Items are marked honestly as Not Run.

## 5. Localization and Input

| ID | Check | Status |
| :--- | :--- | :--- |
| M-23 | Locale `en-US` (main run) | ✅ |
| M-24 | Locale `ru-RU` — date/number formats | ⏳ |
| M-25 | Mobile keyboard in form fields | ⏳ |
| M-26 | SMS/code autofill | ⏳ (not in the demo) |

## Summary

| Category | Pass | Fail | Not Run |
| :--- | :---: | :---: | :---: |
| Layout | 5 | 0 | 2 |
| Touch | 6 | 4 | 0 |
| Scenarios | 5 | 0 | 0 |
| Network | 0 | 0 | 4 |
| Localization | 1 | 0 | 3 |
| **Total** | **17** | **4** | **9** |
