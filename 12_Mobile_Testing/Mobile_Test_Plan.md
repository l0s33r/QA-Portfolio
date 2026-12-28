# Mobile Test Plan

> The 44×44 CSS-pixel target is a usability heuristic / WCAG AAA criterion, not an automated WCAG AA conformance decision. Historical measurements may drift between demo versions.

## 1. Goals

1. Verify the demo application's responsive layout on phones and a tablet.
2. Verify touch scenarios (tap rather than click) and orientation changes.
3. Measure touch target sizes and compare them with the ≥ 44×44 px recommendation.
4. Prepare a device matrix and data for reproducible runs.

## 2. Strategy: Emulation vs Real Devices

| Approach | Pros | Cons | Usage |
| :--- | :--- | :--- | :--- |
| Playwright device emulation | Fast, inexpensive, easy in CI | No actual GPU/gestures/interruptions | Main scenarios, layout, touch targets |
| Chrome DevTools Device Toolbar | Convenient for manual debugging | Chromium only | Exploratory checks |
| Physical devices (Appium) | Real gestures, network, battery | Expensive, slow, requires device farm | Planned final pre-release check |

This repository contains actual emulation runs. Appium configuration is documented in `Appium_Capabilities.md` as the next step.

## 3. Device Matrix

| Profile | Viewport | DPR | OS | Used in Run |
| :--- | :--- | :---: | :--- | :--- |
| iPhone 12 | 390×844 | 3 | iOS 17.4 | ✅ |
| iPhone SE | 375×667 | 2 | iOS 16.6 | ✅ |
| Pixel 7 | 412×915 | 2.625 | Android 14 | ✅ |
| Galaxy S21 | 360×800 | 3 | Android 13 | ✅ |
| iPad mini | 768×1024 | 2 | iPadOS 17.4 | Planned (not run) |

Important: Playwright emulates the viewport and user agent in Chromium. This is **not real Safari/iOS** — real iOS testing requires WebKit and a physical device.

## 4. Network Profiles

| Profile | Latency | Download | Upload |
| :--- | :---: | :---: | :---: |
| 2G edge | 400 ms | 80 kbps | 40 kbps |
| 3G fast | 150 ms | 1600 kbps | 750 kbps |
| 4G LTE | 50 ms | 9000 kbps | 3000 kbps |
| Wi-Fi | 20 ms | 20000 kbps | 10000 kbps |
| Offline | — | 0 | 0 |

Profiles were generated in `mobile-test-data.json` but not applied in the current run (shown honestly as Not Run in the checklist).

## 5. Metrics and Criteria

| Metric | Threshold | Actual |
| :--- | :--- | :--- |
| Horizontal scrolling | None | 0/4 profiles ✅ |
| Touch targets | ≥ 44×44 px | 3 violations → BUG-010 ❌ |
| Tap scenario pass rate | 100% | 20/20 ✅ |
| Full mobile checkout | 100% | 4/4 ✅ |
| Number of xfails (known bugs) | Documented | 12 (3 tests × 4 profiles) |

## 6. Defects Found

| Defect | Description | Status |
| :--- | :--- | :--- |
| BUG-010 | Touch targets < 44 px: menu 20×20, menu items 41, "Add to cart" 34 | Open |
| BUG-007 | "Button overlap at 390px" — not confirmed | Closed, Not a Bug |

## 7. Risks

- Emulation does not reproduce actual gestures and interruptions (calls, notifications).
- The public demo site may change its layout, requiring locator revalidation.
- Five profiles provide limited coverage; physical devices and WebKit are needed for release.

## 8. Result

First run: **4 failed / 20 passed / 8 xfailed** — identified BUG-010.
After marking the identified discrepancy as an expected `xfail`: **20 passed / 12 xfailed in 29.37s**.
Logs: `artifacts/mobile-first-run.log`, `artifacts/mobile-run.log`.
