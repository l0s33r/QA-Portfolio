# UI Test Automation (Python + Pytest + Playwright)

## Structure

```
05_Automation/
├── config.py              # Base URL and test users
├── conftest.py            # Fixtures: browser, page, login_page, logged_in_page
├── pytest.ini             # Settings and custom markers
├── requirements.txt       # Dependencies
├── pages/                 # Page Object Model
│   ├── login_page.py
│   ├── inventory_page.py
│   ├── cart_page.py
│   └── checkout_page.py
└── tests/
    ├── test_login.py      # Positive/negative cases, validation matrix, logout
    ├── test_inventory.py  # Display, sorting, cart badge
    ├── test_cart.py       # Cart contents, removal, navigation
    └── test_checkout.py   # Happy path, required fields, calculations
```

## Installation and Execution

```bash
# 1. Virtual environment
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# 2. Dependencies
pip install -r requirements.txt

# 3. Playwright browser (once)
playwright install chromium

# 4. All tests
pytest

# 5. Smoke tests only
pytest -m smoke

# 6. Specific file / test
pytest tests/test_login.py -k "valid"

# 7. In parallel (if pytest-xdist is installed)
pytest -n auto
```

## Markers

| Marker | Purpose |
| :--- | :--- |
| `smoke` | Critical path: login → catalog → cart → order |
| `regression` | Regression checks |
| `negative` | Negative scenarios and validation |
| `calculation` | Totals and tax checks |
| `ui` | Layout and navigation |

To run only negative scenarios: `pytest -m negative`.

## What the Code Demonstrates

- **Page Object Model** — locators and actions live in `pages/` and keep tests readable. I chose this deliberately: when the layout changed, I only had to edit one file.
- **Pytest fixtures** — session-scoped browser and per-test isolated context. Sharing the browser accelerates execution while separate contexts prevent tests from sharing cookies and cart state.
- **Explicit waits** (`expect`) instead of `sleep` improve test stability.
- **Parametrization** (`@pytest.mark.parametrize`) creates a validation matrix without duplication.
- **Stable locators** — use `data-test` where present, use a semantic selector otherwise (see the analysis below).
- **Calculation checks** — `pytest.approx` for currency amounts.

## What Failed Initially and How I Fixed It

The first actual run produced **4 failed / 22 passed**. The log is saved in `artifacts/pytest-first-run.log`; the final log is in `artifacts/pytest-run.log` (26 passed).

| Problem | Cause | Resolution |
| :--- | :--- | :--- |
| 3 sorting tests timed out after 30 s | Waited for `[data-test="product_sort_container"]`, but the target site does not have this attribute | Switched to `select.product_sort_container` |
| Product-detail test saw 6 elements instead of one | Hidden catalog cards remain in the DOM on the product page with the same `data-test` | Used `.inventory_details_name` from the details container |
| An assertion sometimes ran on the old page | The SPA changes the URL asynchronously after a click | Added `wait_for_url("**/inventory-item.html?id=*")` |

Lesson learned: `data-test` is useful, but not every element has it. I now inspect the actual DOM in DevTools before writing a locator.

## Example Result

```
collected 26 items
tests/test_cart.py::test_cart_holds_added_items PASSED
tests/test_checkout.py::test_total_calculation PASSED
tests/test_inventory.py::test_sort_by_price_low_to_high PASSED
tests/test_login.py::test_login_validation_matrix[case-sensitive-password] PASSED
...
26 passed in 22.50s
```

## CI/CD

Automated tests run in GitHub Actions when files in `05_Automation` change and on manual dispatch (`workflow_dispatch`); see `.github/workflows/automation-ci.yml` in the repository root.
