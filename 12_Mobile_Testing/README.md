# Mobile Testing

> The 44×44 CSS-pixel target is a usability heuristic / WCAG AAA criterion, not an automated WCAG AA conformance decision. Historical measurements may drift between demo versions.

## Files

| File | Purpose |
| :--- | :--- |
| `generate_mobile_data.py` | Device profile, network, locale, and phone number generator (seed=42) |
| `Mobile_Checklist.md` | Checklist: layout, touch, scenarios, network, locale |
| `Mobile_Test_Plan.md` | Emulation vs real-device strategy, matrix, metrics |
| `Appium_Capabilities.md` | Ready-to-use capabilities for real iOS/Android devices |
| `MOBILE_TESTING_GUIDE.md` | Detailed guide: Android Studio, Xcode, TestFlight, resuming mobile tests after a month |
| `conftest.py` | Playwright mobile context fixtures (`is_mobile=True`, `has_touch=True`) |
| `test_mobile.py` | 8 parametrized tests × 4 profiles |
| `artifacts/mobile-test-data.json` | 5 profiles, 5 networks, 4 locales, 12 phone numbers, 8 postal codes |
| `artifacts/mobile-first-run.log` | First run: 4 failed / 20 passed / 8 xfailed |
| `artifacts/mobile-run.log` | Final result: 20 passed / 12 xfailed in 29.37s |

## Execution

```bash
pip install -r ../05_Automation/requirements.txt
playwright install chromium

python generate_mobile_data.py
python -m pytest
```

## Coverage

- **Layout:** no horizontal scrolling on four profiles or after landscape rotation.
- **Tap interaction:** login, adding items to cart, complete checkout using `tap()`.
- **Touch targets:** compare button sizes with the 44×44 px minimum.
- **BUG-007 regression:** a separate test proves that the product name and button do not overlap.

## Actual Findings

1. **BUG-007 closed as Not a Bug.** `overlapPx` was negative on all four profiles — the button does not overlap the title. The initial observation was incorrect.
2. **BUG-010 is open.** The "Open Menu" button is 20×20 px, menu entries are 41 px, and "Add to cart" is 34 px. All fall below the recommended 44 px.
3. The first run had four failures specifically for the size of "Add to cart". After marking the expected discrepancy as `xfail(strict=True)`, tests are green but the defect remains visible: each xfail states BUG-010 as its reason.

## Why xfail Instead of Deleting the Test?

`xfail(strict=True)` is a transparent way to indicate that a test is expected to fail until a bug is fixed.
Once a developer enlarges the touch targets, the test passes and pytest reports
**XPASS (strict)**, signaling that the bug is resolved and the xfail marker can be removed.

## After BUG-010 Is Fixed

Once touch targets measure 44×44 px:

1. Remove `@pytest.mark.xfail(strict=True)` from three tests in `test_mobile.py`
   (`test_add_to_cart_touch_target_is_large_enough`, `test_menu_button_touch_target`, `test_sidebar_links_touch_target`).
2. Remove `@pytest.mark.known_bug` wherever it was used solely for xfail.
3. Run the mobile tests. If they previously reported XPASS (strict), the runs should now be green without xfails. Do not retain xfail after fixing the bug; CI will fail with XPASS.
