# Exploratory Session Charter

| Parameter | Value |
| :--- | :--- |
| **Title** | Checkout and catalog: identify hidden discrepancies |
| **Time** | 45 minutes (time-boxed) |
| **System Under Test** | Sauce Demo, https://www.saucedemo.com |
| **Environment** | Chrome 120, Windows 11, desktop 1440×900 + mobile 390×844 |
| **Test Data** | `standard_user`, `problem_user`, `performance_glitch_user` |
| **Tester** | Portfolio QA exercise |

## Session Goal

Find defects and discrepancies not covered by the checklist or test cases, and record them as distinct findings or requirements clarifications.

## Exploration Scope

- Catalog: sorting, cards, navigation, DOM state after navigation.
- Cart: recalculation of totals, item removal, state reset.
- Checkout: validation, calculations, invalid data handling.
- Different user types (`problem_user`, `performance_glitch_user`).

## Out of Scope

- Performance testing (covered in `07_Performance_Testing`).
- Full WCAG audit (not covered; focused axe examples in `11_Accessibility`).
- API (covered in `03_API_Testing`).

## Heuristics (SFDCPOTI)

| Letter | Heuristic | What to Check |
| :--- | :--- | :--- |
| S | Structure | Whether all elements are available and navigation is intact |
| F | Function | Whether every button does what it promises |
| D | Data | Invalid values and boundaries in forms |
| C | Configuration | Different browsers and viewports |
| P | Platform | Desktop / mobile |
| I | Interoperability | Cart ↔ checkout ↔ reset app state |

## Recording Rules

- Record each finding briefly with steps, time, and a hypothesis.
- If confirmed, file a bug report using the template.
- If not confirmed, keep a note marked `Not a Bug` (like BUG-009).
- After the session, spend 10 minutes reviewing findings and updating the checklist.

## Time-Box

| Block | Time |
| :--- | :---: |
| Warm-up and environment checks | 5 min |
| Catalog and sorting | 10 min |
| Cart and checkout | 15 min |
| Different users | 10 min |
| Review findings | 5 min |
