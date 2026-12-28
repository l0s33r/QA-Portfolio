# Exploratory Session Notes

> Date: 30.11.2026 · Duration: 45 min · Charter: [`Session_Charter.md`](./Session_Charter.md)

## Timeline

| Time | Action | Observation |
| :--- | :--- | :--- |
| 00:05 | Opened the catalog and inspected the DOM | The sorting selector has no `data-test`, only class `product_sort_container` |
| 00:12 | Clicked a product card | Hidden catalog cards remain in the product-page DOM with the same `data-test` |
| 00:18 | Checked sorting as `problem_user` | Price order does not match the selected option → BUG-005 |
| 00:24 | Added 2 products, removed one from the cart | Thought the total was not recalculated → reported BUG-001; later disproved by a screenshot |
| 00:31 | Opened checkout with postal code `abc` | The form accepted letters → BUG-006 |
| 00:36 | Checked `problem_user` | Duplicate cards and mismatched images → BUG-003, BUG-004 |
| 00:41 | Ran axe-core on login and catalog pages | 0 violations → BUG-009 closed as Not a Bug |

## Findings

| # | Finding | Classification | Destination |
| :--- | :--- | :--- | :--- |
| 1 | Sorting selector lacks `data-test` | Application characteristic, not a bug | Locator fixed in `05_Automation/pages/inventory_page.py` |
| 2 | Hidden catalog cards in details DOM | SPA characteristic | Selector fixed in `test_inventory.py` |
| 3 | Sorting for `problem_user` | Defect | BUG-005 |
| 4 | Total appeared not to recalculate | False finding | BUG-001 → Closed, Not a Bug |
| 5 | Postal Code accepts letters | Defect / requirements clarification | BUG-006 |
| 6 | Duplicates and incorrect images | Test-user defects | BUG-003, BUG-004 |
| 7 | Images appeared visually to lack ALT | False positive | BUG-009 → Closed, Not a Bug |

## Reflection

- Findings 1 and 2 are not product bugs, but **test bugs**. The exploratory session helped identify them before automated tests failed in CI. I then added "inspect the DOM before writing a locator" to the checklist.
- I almost reported missing ALT attributes but decided to verify them with a tool. That prevented a false defect in the report. Lesson: a visual observation is a hypothesis, not a fact.
- For the same reason, three more findings were later closed: cart total (correct recalculation, $10.79 in the screenshot), hidden login validation (error visible for 1000 ms), and overlap at 390 px. All four closures are supported by evidence in `13_Evidence/`.
- The time-box was useful: at minute 40, I stopped exploring and reviewed the findings instead of endlessly experimenting with the catalog.

## Next Session Improvements

- Prepare a table of heuristics in advance and mark each one as it is checked.
- Record not only findings, but exactly how they were reached; reproduction steps make them easier to reconstruct.
- Update the checklist immediately after the session. The two new checks (DOM structure and axe-core) in `01_Test_Documentation/Checklist.md` came from this session.
