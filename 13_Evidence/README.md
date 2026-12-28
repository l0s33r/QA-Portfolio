# Screenshot Evidence

All images were **actually captured** through Playwright by `capture_evidence.py`.
Desktop: 1920×1080; mobile: 390×844 (native device viewport, DPR 3).
No drawn interfaces, only what the browser returned.

## Catalog

| File | Visible Content | Purpose |
| :--- | :--- | :--- |
| `01_login_page_1920x1080.png` | Login form | Baseline entry point |
| `02_login_validation_1920x1080.png` | "Username is required" | Evidence for **BUG-002 → Not a Bug**: error consistently visible |
| `03_catalog_1920x1080.png` | Catalog of 6 products | Initial state for cart scenarios |
| `04_cart_two_items_1920x1080.png` | Two cart items | Initial data for recalculation checks |
| `05_checkout_after_remove_1920x1080.png` | After removal: Item total $9.99, Tax $0.80, **Total $10.79** | Evidence for **BUG-001 → Not a Bug**: total recalculated |
| `06_order_complete_1920x1080.png` | "Thank you for your order!" | Successful critical path |
| `07_bug006_alpha_postal_code_1920x1080.png` | Postal code `abc` accepted; order reached overview | Evidence of open **BUG-006** |
| `08_mobile_catalog_390x844.png` | Catalog on iPhone 12 | Layout without horizontal scrolling |
| `09_bug010_touch_target_390x844.png` | Menu button outlined and labeled **20×20 px** | Evidence of **BUG-010**; outline placed using actual DOM coordinates |

`capture-manifest.json` contains capture UTC timestamps, viewports, and the element coordinates measured for annotation.

## Recapture

```bash
pip install -r ../05_Automation/requirements.txt
playwright install chromium
python capture_evidence.py
```

## Why the Final Screenshot Annotation Is Trustworthy

The outline and label are added **over** the actual screenshot, but their coordinates and dimensions come from `getBoundingClientRect()` on the real browser element at capture time. I do not estimate the size visually: 20×20 is a measured value, not a decorative label.
