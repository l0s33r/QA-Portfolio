# Test Plan

> Example of a mid-level test plan: goals, scope, strategy, environments, readiness criteria, and risks.

## 1. General Information

| Parameter | Value |
| :--- | :--- |
| **Project** | Sauce Demo — demo online store |
| **Application Version** | 1.0.0 |
| **Release Type** | Pre-release regression run |
| **Testing Period** | 30.11.2026 – 07.12.2026 |
| **Testing Owner** | Portfolio QA exercise |
| **Document Status** | Draft → Approved |

## 2. Test Goals

1. Confirm the critical user journey works: login → catalog → cart → checkout.
2. Verify that the authentication and checkout forms meet requirements (validation, error messages).
3. Evaluate calculation accuracy (item costs, 8% tax, final total).
4. Verify cross-browser and mobile compatibility for key scenarios.
5. Collect evidence (checklists, test cases, bug reports, automated tests) to evaluate release quality.

## 3. Scope

**In scope:**
- Functional testing: Authentication, Catalog, Cart, Checkout.
- UI/UX and responsive design (Desktop 1366×768, 1920×1080; Mobile 390×844).
- Calculation and boundary value checks.
- API testing (separate repository section — `03_API_Testing`).
- Automated smoke tests (separate section — `05_Automation`).

**Out of scope:**
- Performance testing (separate basic-level section `07_Performance_Testing`).
- Full accessibility audit (WCAG 2.1 AA) — basic checks only.
- Third-party payment gateway testing (the demo application does not use them).

## 4. Test Strategy

| Level / Type | Approach | Tools | Artifact |
| :--- | :--- | :--- | :--- |
| Smoke | Manual + automated | Playwright + Pytest | `Checklist.md`, `tests/test_smoke.py` |
| Functional | Manual, based on test cases | Browser DevTools | `Test_Cases.md` |
| API | Request collection + assertions | Postman / Newman | `Demo_API.postman_collection.json` |
| Data | SQL integrity checks | MySQL / PostgreSQL | `04_SQL/Queries.sql` |
| Automation | Page Object Model | Python, Pytest, Playwright | `05_Automation/` |
| Logs | Error analysis by trace ID | Kibana (KQL) | `06_Logs_Analysis/` |

**Prioritization:** critical path (P1) → validation and calculations (P2) → UI/responsiveness (P3).

## 5. Test Environment

| Component | Value |
| :--- | :--- |
| URL | https://www.saucedemo.com |
| Browsers | Chrome 120+, Firefox 121+, Edge 120, Safari 17 |
| OS | Windows 11 / macOS 14 / Android 14 / iOS 17 |
| Test Users | `standard_user`, `locked_out_user`, `problem_user`, `performance_glitch_user` (password for all: `secret_sauce`) |
| Test Data | Catalog products, valid/invalid checkout forms |

## 6. Entry Criteria

- The application is accessible via HTTPS and the critical path is not blocked.
- Requirements or requirement descriptions are available (scenario descriptions in the demo project).
- Test users and data are prepared.

## 7. Exit Criteria

| Metric | Threshold |
| :--- | :--- |
| Critical Path Coverage (Smoke) | 100% ✅ |
| Planned Test Case Execution | ≥ 95% |
| Open Critical / High Bugs | 0 |
| Open Medium Bugs | ≤ 2 (with an agreed workaround) |
| Automated Test Pass Rate | ≥ 95% |

## 8. Risks and Mitigations

| Risk | Likelihood | Impact | Mitigation |
| :--- | :--- | :--- | :--- |
| Demo site unavailable | Medium | High | Use a local mirror / backup environment; record the blockage |
| User registration unavailable | High | Medium | Use built-in demo users |
| Layout changes break locators | Medium | Medium | Page Object Model and `data-test` attributes |
| Unstable network latency | Low | Medium | Explicit Playwright waits (`expect`) instead of `sleep` |
| Disagreement about expected behavior (postal code) | Medium | Low | Record the question in the bug report and request requirements clarification |

## 9. Schedule (Example)

| Phase | Duration | Artifact |
| :--- | :--- | :--- |
| Requirements analysis, test design | 1 day | `Test_Design_Techniques.md` |
| Write checklist and test cases | 1 day | `Checklist.md`, `Test_Cases.md` |
| Manual execution, bug reporting | 2 days | `Bug_Reports.md` |
| API testing | 1 day | Postman collection |
| Critical path automation | 2 days | `05_Automation/` |
| Regression, reporting | 1 day | Report / checklist results |

## 10. Reporting

- Testing status is updated in the checklist and the test case summary table.
- Defects are reported using the template in `02_Bug_Reports/Bug_Report_Template.md`.
- Daily brief status: "passed / failed / blocked / not run", plus a list of Critical/High defects.
- Final report: exit criteria, metrics, release recommendation (Go / No-Go).
