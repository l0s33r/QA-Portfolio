# Defect Analysis

> **Historical practice artifact.** Results describe the original demo exercise; they are not current release evidence. See the [deterministic Quality Lab](../14_Quality_Lab) for current automated checks.

> Source: `02_Bug_Reports/Bug_Reports.md` (10 recorded findings, 30.11.2026).

## 1. Distribution by Status

| Status | Count | Share |
| :--- | :---: | :---: |
| Open | 6 | 60% |
| Closed — Not a Bug | 4 | 40% |

## 2. Distribution by Severity

| Severity | Count | Keys |
| :--- | :---: | :--- |
| Critical / Blocker | 0 | — |
| Major | 4 | BUG-006 is open; BUG-001, 002, 007 were closed as Not a Bug |
| Minor | 5 | BUG-003, 004, 005, 008, 010 — all open |
| Trivial | 1 | BUG-009 closed as Not a Bug |

## 3. Distribution by Component

| Component | Defects | Notes |
| :--- | :---: | :--- |
| Cart / Checkout | 2 | BUG-001 closed (correct recalculation), BUG-006 open |
| Catalog | 3 | BUG-003, 004, 005 — all for `problem_user` |
| Authorization | 1 | BUG-002 closed (validation consistently displayed) |
| UI / Responsive | 1 | BUG-007 — false positive, closed |
| UI / Mobile | 1 | BUG-010 — touch target dimensions |
| Performance | 1 | BUG-008 — `performance_glitch_user` |
| Accessibility | 1 | BUG-009 — false positive, closed |

## 4. Key Observations

1. **The only open Major defect is in checkout.** BUG-006 (postal code) affects order data rather than only presentation. BUG-001 initially appeared Major too, but the total was confirmed to recalculate correctly and the bug was closed.
2. **Three defects are tied to `problem_user`.** This is a special demo-site test user, so these findings do not block the release. They demonstrate negative testing and the distinction between a test-environment characteristic and an actual product defect.
3. **Four of ten findings were closed as Not a Bug.** BUG-009 was disproved by axe-core; BUG-007 by bounding-box measurements; BUG-001 by a screenshot of the correct recalculation ($10.79); BUG-002 by measuring login error visibility at 0/50/100/300/1000 ms. In place of questionable findings, evidence was recorded. This is a normal result of exploratory testing: it is important not only to report bugs but to verify their existence.
4. **The actual mobile issue was different.** We expected overlap but found undersized touch targets (BUG-010: 20 / 34 / 41 px rather than 44). Exploratory checks and measurements provided more information than visual observation.
5. **There is no defect trend yet.** Only one complete run exists; at least a second measurement after fixes is needed before claiming growth or decline. The report states this explicitly rather than inventing a trend.

## 5. Fix Priorities

| Order | Defect | Rationale |
| :--- | :--- | :--- |
| 1 | BUG-006 | Invalid order data, shipping integration risk; first clarify the requirement |
| 2 | BUG-010 | Mobile touch targets of 20/34/41 px make accurate tapping difficult |
| 3 | BUG-003…005 | Characteristics of `problem_user`, scheduled test-environment fixes |
| 4 | BUG-008 | Slow checkout for `performance_glitch_user`, scheduled fix |

## 6. Process Recommendations

- Retain the order-total-equals-item-sum check in automated tests and the SQL run (`04_SQL/Queries.sql`, query 7.1). It showed BUG-001 was a false finding and protects against regression.
- Bugs now have actual evidence in `13_Evidence/`; in an actual Jira project, the corresponding screenshot or video would be attached to each issue.
- Clarify postal code and login length requirements before the next run to resolve the disputed negative cases (TC-05, TC-11).
- Track defects across runs: opened / closed / reopened / not a bug.

## 7. Related Reports

Summary metrics and release verdict: [`Test_Summary_Report.md`](./Test_Summary_Report.md).
Requirement-to-defect traceability: [`Traceability_Matrix.md`](./Traceability_Matrix.md).
