# BDD Specifications (Gherkin)

## Files

| File | Coverage |
| :--- | :--- |
| `login.feature` | Valid login, validation matrix, lockout, logout |
| `cart.feature` | Adding/removing items, empty cart, navigation |
| `checkout.feature` | Happy path, calculations, required fields, known bug, cancellation |

Keywords are in English (so any Cucumber runner can parse them); the existing step text is in Russian.
The files use Gherkin syntax and can be executed through a CLI runner
(behave / pytest-bdd) once step definitions are connected.

## Mapping to Automated Tests

Scenarios do not duplicate automated tests; they describe **behavior in the language of requirements**.
Each scenario is mapped to an implementation in `05_Automation/tests/`:

| Scenario | Automated Test |
| :--- | :--- |
| Successful login | `test_login_with_valid_credentials` |
| Login form validation error | `test_login_validation_matrix` (parametrization) |
| Logout | `test_logout` |
| Add a product | `test_add_to_cart_updates_badge` |
| Remove a product | `test_remove_item_from_cart` |
| Empty cart | `test_empty_cart` |
| Complete checkout | `test_checkout_happy_path` |
| Calculate the total | `test_total_calculation` |
| Required fields | `test_checkout_required_fields` (parametrization) |
| Return to cart | `test_cancel_returns_to_cart` |

## Why Gherkin Rather Than Test Cases Alone?

- Scenario descriptions are readable by both developers and product managers.
- `Scenario Outline` with `Examples` is analogous to Pytest parametrization: one scenario, multiple inputs.
- The `@known-bug` tag marks a known discrepancy (BUG-006) directly in the feature rather than concealing it.

## Deliberately Out of Scope

Step definitions and a separate Cucumber runner are not included:
the tests are already implemented using Pytest, and a second runner would duplicate maintenance.
If BDD were the project's main approach, I would integrate `pytest-bdd`
and reuse the existing Page Objects from `05_Automation/pages/`.
