# Test Summary Report

> **Historical practice artifact.** Results describe the original demo exercise; they are not current release evidence. See the [deterministic Quality Lab](../14_Quality_Lab) for current automated checks.

| Parameter | Value |
| :--- | :--- |
| **Project** | Sauce Demo (web application) + Restful-Booker API |
| **Version / Build** | 1.0.0 |
| **Period** | 30.11.2026 |
| **Type** | Regression run + automation + API + database + logs |
| **Role** | Portfolio QA exercise |
| **Verdict** | ✅ **Conditional Go** — no critical defects; 1 Major requires requirements clarification |

---

## 1. Executive Summary

The critical path works, and automated, API, and mobile tests are green. Of 10 recorded findings,
**4 were closed as Not a Bug** after verification using tools (BUG-001, 002, 007, 009).
Six defects remain open: 1 Major (BUG-006 — postal code format clarification) and 5 Minor.

The release decision is a **conditional Go**: clarify the postal code requirement before deployment
and schedule a fix for mobile touch targets (BUG-010). There are no blocking defects.

## 2. Completed Work

| Test Type | Artifact | Result |
| :--- | :--- | :--- |
| Manual checklist | `01_Test_Documentation/Checklist.md` | 59 Pass · 2 Fail · 2 Blocked · 3 Not Run |
| Test cases | `01_Test_Documentation/Test_Cases.md` | 12 Pass · 1 Fail · 0 Blocked · 1 Not Run |
| Test design | `Test_Design_Techniques.md`, `Test_Plan.md` | 7 techniques, plan with Entry/Exit criteria |
| Bug reports | `02_Bug_Reports/Bug_Reports.md` | 10 findings: 6 Open, 4 Closed (Not a Bug) |
| Screenshots | `13_Evidence/` | 9 actual screenshots, desktop 1920×1080 + mobile 390×844 |
| API (Postman/Newman) | `03_API_Testing/` | 15 requests, 32 assertion, 0 failed |
| SQL | `04_SQL/` | 26 queries executed, 0 errors |
| UI automation | `05_Automation/` | 26 tests, 26 passed in 22.50 s |
| Log analysis | `06_Logs_Analysis/` | Incident investigation, 30+ KQL queries |
| Performance | `07_Performance_Testing/` | 123 requests, 0 failures, p95 500 ms |
| Accessibility | `11_Accessibility/` | 0 violations on 2 pages (axe-core) |
| Mobile tests | `12_Mobile_Testing/` | 20 passed · 12 xfailed (3 known bug tests × 4 profiles) |

## 3. Metrics

| Metric | Value | Notes |
| :--- | :--- | :--- |
| Test case pass rate | 12/14 = 85.7% | 1 Fail, 1 Not Run |
| Checklist pass rate | 59/66 = 89.4% | All statuses included |
| Automated test pass rate (final) | 26/26 = 100% | First run 22/26 |
| API pass rate (final) | 32/32 = 100% | First run 26/31 |
| Mobile pass rate (final) | 20/20 = 100% | Plus 12 xfails for BUG-010 |
| Open Critical/High | 0 | — |
| Open Major | 1 | BUG-006 — requires requirements clarification |
| Error rate under load | 0% | 0/123 |
| Avg API response (Newman) | 206 ms | min 167, max 575 |
| Avg response under load | 276 ms | 10 VUs, 30 s, p95 500 ms |

## 4. Deviations from the Plan

- TC-05 (login length boundaries) was **not run** because the maximum length requirement is not documented. Clarify it with the analyst and add the check.
- TC-14 (mobile viewport) was initially blocked by BUG-007, but checks on four profiles did not confirm overlap. The bug was closed as Not a Bug and the test case changed to Pass. BUG-010 (touch-target dimensions) was opened instead.
- The full 50-VU stress test was not run on the public demo server; only a 10-VU pilot was performed.
- Network profiles and locale `ru-RU` were not applied during the mobile run and are marked Not Run.

## 5. Exit Criteria

| Criterion | Threshold | Actual | Status |
| :--- | :--- | :--- | :--- |
| Critical path | 100% | 100% | ✅ |
| Test case execution | ≥ 95% | 92.9% (13/14) | ❌ |
| Open Critical/High | 0 | 0 | ✅ |
| Open Major (blocking) | 0 | 0 | ✅ |
| Open Major (requirements clarification) | ≤ 1 | 1 (BUG-006) | ⚠️ |
| Successful automated tests | ≥ 95% | 100% | ✅ |
| Mobile touch targets | ≥ 44 px | 20 / 34 / 41 px | ⚠️ (does not block release) |

## 6. Recommendation

**Conditional Go.** The critical path and automated checks are green, with no blocking defects.
Before release:

1. Clarify postal code format (BUG-006) and maximum login length (TC-05).
2. Schedule touch-target fixes to 44×44 px (BUG-010). After this, the 12 mobile xfails will produce XPASS and automatically confirm the fix.
3. Rerun the checklist and test cases to raise execution from 92.9% to ≥ 95%.
4. When application code changes, rerun `pytest`, Newman, and the mobile tests.

## 7. Appendices

- Actual run logs: `05_Automation/artifacts/`, `03_API_Testing/artifacts/`,
  `04_SQL/artifacts/`, `07_Performance_Testing/artifacts/`, `11_Accessibility/artifacts/`,
  `12_Mobile_Testing/artifacts/`.
- Defect analysis: [`Defect_Analysis.md`](./Defect_Analysis.md).
- Traceability: [`Traceability_Matrix.md`](./Traceability_Matrix.md).
- Archived dashboard with log-derived metrics: [`dashboard.html`](./dashboard.html) (generator — `generate_dashboard.py`).
- Screenshot evidence: [`../13_Evidence/`](../13_Evidence/).

> Signature: ____________ Date: ____________
