# QA Portfolio

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?logo=pytest&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-2EAD33?logo=playwright&logoColor=white)
![Postman](https://img.shields.io/badge/Postman-FF6C37?logo=postman&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-4479A1?logo=mysql&logoColor=white)
![Kibana](https://img.shields.io/badge/Kibana-005571?logo=kibana&logoColor=white)
![Jira](https://img.shields.io/badge/Jira-0052CC?logo=jira&logoColor=white)
![Locust](https://img.shields.io/badge/Locust-22A3A5?logo=locust&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white)
![CI status](https://img.shields.io/github/actions/workflow/status/l0s33r/QA-Portfolio/automation-ci.yml?label=CI)
![pre-commit status](https://img.shields.io/github/actions/workflow/status/l0s33r/QA-Portfolio/pre-commit.yml?label=pre-commit)

> My practical examples cover test design and documentation, bug reports, API testing, SQL, UI automation, log analysis, and performance testing.
> I designed, automated, and verified the work myself, rather than merely checking it manually.

---

## 🧠 Approach

- **Focus:** functional and API testing, Python automation, database verification, and incident investigation through logs.
- **Methodology:** test design (equivalence partitioning, boundary values, pairwise testing, and decision tables), Agile / Scrum.
- **Principle:** reproduce and document a bug before writing an assertion. The repository's checks are backed by actual runs, not only plans.
- **Habit:** retain the initial failing run alongside the final one to show what went wrong and how it was fixed.

---

## 🛠 Feature Coverage

| Skill | Tools | Evidence |
| :--- | :--- | :--- |
| **Test design and documentation** | Checklists, test cases, test plans, BVA, pairwise | [01_Test_Documentation](./01_Test_Documentation) |
| **Bug tracking** | Jira-style reports, Severity/Priority, reproduction steps | [02_Bug_Reports](./02_Bug_Reports) |
| **API testing** | Postman, Newman, REST, JS assertions | [03_API_Testing](./03_API_Testing) |
| **Database testing** | SQL: JOIN, GROUP BY/HAVING, subqueries, CTEs, window functions | [04_SQL](./04_SQL) |
| **UI automation** | Python, Pytest, Playwright, Page Object Model | [05_Automation](./05_Automation) |
| **Log analysis** | Kibana, KQL, correlation by `trace.id`, incident investigation | [06_Logs_Analysis](./06_Logs_Analysis) |
| **Performance testing** | Locust, NFRs, p95/p99, RPS | [07_Performance_Testing](./07_Performance_Testing) |
| **BDD specifications** | Gherkin, Scenario Outline, tags | [08_BDD_Features](./08_BDD_Features) |
| **Exploratory testing** | Charter, SFDCPOTI heuristics, time-box | [09_Exploratory_Testing](./09_Exploratory_Testing) |
| **Test data** | Python, deterministic seed, SQL/JSON | [10_Test_Data](./10_Test_Data) |
| **Accessibility** | axe-core, WCAG 2.1 A/AA, Playwright | [11_Accessibility](./11_Accessibility) |
| **Mobile testing** | Device emulation, tap scenarios, profile generator, Appium capabilities | [12_Mobile_Testing](./12_Mobile_Testing) |
| **Reporting and analytics** | Test Summary, Defect Analysis, Traceability, live dashboard | [Reports](./Reports) |
| **Visual evidence** | Actual screenshots at 1920×1080 and 390×844 | [13_Evidence](./13_Evidence) |
| **CI/CD** | GitHub Actions: UI + API + SQL + a11y + mobile | [.github/workflows](./.github/workflows) |

---

## 🔁 Testing Pipeline

```mermaid
flowchart TD
    G["Goals and risks<br/>Test Plan · 01"] --> D["Test design<br/>checklists, cases, BVA/pairwise · 01"]
    D --> M["Manual checks and bugs<br/>02 · exploratory 09"]
    D --> A["Layered automation"]
    A --> API["API: Newman · 03"]
    A --> SQL["Data: SQL checks · 04"]
    A --> UI["UI: Playwright + POM · 05"]
    A --> LOG["Logs: Kibana/KQL · 06"]
    A --> PERF["Load: Locust · 07"]
    A --> BDD["BDD: Gherkin · 08"]
    A --> DATA["Test data: generator · 10"]
    A --> A11Y["Accessibility: axe · 11"]
    A --> MOB["Mobile: emulation · 12"]
    M --> R["Reporting<br/>Test Summary · Defect Analysis · Traceability · Reports/"]
    API --> R
    SQL --> R
    UI --> R
    LOG --> R
    PERF --> R
    MOB --> R
    R --> PG["GitHub Pages (planned)<br/>dashboard.html + evidence"]
    CI["GitHub Actions · 5 jobs<br/>path-filtered push/PR + weekly schedule Mon 06:00 UTC"] -.-> A
    CI -.-> R
    EV["Evidence: first-run and final logs,<br/>screenshots 1920×1080 / 390×844 · 13"] -.-> R
```

## 📂 Repository Structure

```text
QA-Portfolio/
├── 01_Test_Documentation/
│   ├── Checklist.md                 # Smoke, UI, authentication, boundary values (60+ checks)
│   ├── Test_Cases.md                # 14 detailed cases + requirements coverage matrix
│   ├── Test_Plan.md                 # Goals, strategy, environment, Entry/Exit criteria, risks
│   └── Test_Design_Techniques.md    # 7 test design techniques with examples
├── 02_Bug_Reports/
│   ├── Bug_Reports.md               # 9 Jira-style bugs + Severity × Priority matrix
│   └── Bug_Report_Template.md       # Reusable bug report template
├── 03_API_Testing/
│   ├── Demo_API.postman_collection.json  # 15 requests, 32 assertions, variables and pre-request scripts
│   ├── Demo_API.postman_environment.json # Importable environment
│   ├── API_Test_Cases.md                 # 17 API test cases
│   ├── README.md                         # Import into Postman and run via Newman
│   └── artifacts/                        # newman-first-run.log (5 failed) + newman-run.log (0 failed)
├── 04_SQL/
│   ├── schema.sql                   # 7 tables + test data with deliberate anomalies
│   ├── Queries.sql                  # 26 queries: JOIN, aggregation, CTEs, windows, data QA
│   ├── run_checks.py                # Adapt schema to SQLite and run all queries
│   ├── README.md                    # Data model, instructions, sample findings
│   └── artifacts/query-results.log  # Actual output of 26 queries
├── 05_Automation/
│   ├── config.py                    # Base URL, users, viewport
│   ├── conftest.py                  # Browser and authenticated-page fixtures
│   ├── pytest.ini                   # Markers and configuration
│   ├── requirements.txt
│   ├── pages/                       # Page Object Model (login, inventory, cart, checkout)
│   ├── tests/                       # 26 test cases (including parametrization)
│   ├── README.md                    # Installation, execution, markers, failure analysis
│   └── artifacts/                   # pytest-first-run.log (4 failed) + pytest-run.log (26 passed)
├── 06_Logs_Analysis/
│   ├── sample_logs.jsonl            # 27 anonymized events from 4 microservices
│   ├── Kibana_KQL_Examples.md       # 30+ KQL queries and alerting rules
│   └── Log_Analysis_Report.md       # Incident walkthrough, hypothesis, recommendations
├── 07_Performance_Testing/
│   ├── locustfile.py                # 4 weighted scenarios with custom checks
│   ├── Performance_Test_Plan.md     # NFRs, workload model, metrics, criteria
│   ├── README.md                    # UI and headless execution
│   └── artifacts/                   # locust-run.log, HTML report, stats.csv
├── 08_BDD_Features/
│   ├── login.feature                # Login, validation, logout
│   ├── cart.feature                 # Cart and navigation
│   ├── checkout.feature             # Checkout, calculations, known bug
│   └── README.md                    # Scenario-to-automation mapping
├── 09_Exploratory_Testing/
│   ├── Session_Charter.md           # Goal, scope, heuristics, time-box
│   ├── Session_Notes.md             # Timeline and findings from an actual session
│   └── README.md
├── 10_Test_Data/
│   ├── generate_data.py             # Deterministic generator (seed=42)
│   ├── README.md
│   └── artifacts/                   # generated-data.json + generated-inserts.sql
├── 11_Accessibility/
│   ├── axe_check.py                 # axe-core 4.10.2 via Playwright
│   ├── README.md
│   └── artifacts/axe-results.json   # 0 violations on 2 pages
├── 12_Mobile_Testing/
│   ├── generate_mobile_data.py      # 5 profiles, 5 networks, 4 locales, phone numbers
│   ├── Mobile_Checklist.md          # Layout, touch, scenarios, network
│   ├── Mobile_Test_Plan.md          # Emulation vs real devices, metrics
│   ├── Appium_Capabilities.md       # Configurations for real iOS/Android devices
│   ├── conftest.py / test_mobile.py # 8 tests × 4 profiles (tap, landscape, checkout)
│   ├── README.md
│   └── artifacts/                   # mobile-test-data.json, two run logs
├── 13_Evidence/
│   ├── capture_evidence.py          # Capture actual screenshots at 1920×1080 + 390×844
│   ├── README.md
│   └── artifacts/                   # 9 PNG files + capture-manifest.json
├── Reports/
│   ├── Test_Summary_Report.md       # Run outcomes, metrics, conditional Go
│   ├── Defect_Analysis.md           # Defect distribution and prioritization
│   ├── Traceability_Matrix.md       # Requirements ↔ tests ↔ bugs ↔ automation ↔ SQL
│   ├── Working_Process.md           # Requirements, team, defect lifecycle
│   ├── generate_dashboard.py        # Collect metrics from logs
│   ├── dashboard.html               # Live dashboard with screenshot gallery
│   └── dashboard-data.json          # Machine-readable metrics
├── .github/workflows/
│   └── automation-ci.yml            # 5 jobs: UI, API, SQL, accessibility, mobile
├── LICENSE                          # MIT
└── README.md
```

---

## 🔍 Key Artifacts

### Test Design

- A checklist of **60+ checks** organized into Smoke, login, catalog, cart, checkout, UI, and boundary values.
- **14 test cases** with priorities, preconditions, steps, expected results, and a requirements coverage matrix.
- A test plan with entry/exit criteria and **7 test design techniques** with practical examples.

### Bug Reports

- **10 recorded findings**: 6 open (1 Major, 5 Minor) and 4 closed as **Not a Bug**: cart total, login validation, ALT attributes, and overlap at 390 px. All four hypotheses were disproved by measurements and screenshots.
- Each report includes the environment, steps, actual/expected result, reproducibility, and workaround.
- A **Severity × Priority** matrix, defect analysis, and new bug report template.

### API

- A Postman collection of 15 requests: health check, authentication, booking CRUD, and negative scenarios.
- Checks for status codes, response time, JSON structure, and field types.
- Passes `token`, `bookingId`, and `filteredBookingId` between requests; runs via Newman.
- The collection records **actual discrepancies with the documentation**: `POST /auth` returns 200 for an incorrect password, the list returns only IDs, and `additionalneeds` is optional.

### SQL

- A seven-table schema containing deliberately dirty data: inconsistent totals, a canceled yet paid order, and an active product with zero stock.
- **26 queries** detect these anomalies: `JOIN`, `LEFT JOIN + IS NULL`, `GROUP BY/HAVING`, `IN/NOT EXISTS`, `ROW_NUMBER`, `RANK`, `CTE`, `UNION ALL`.
- `run_checks.py` runs them locally using SQLite and writes actual output to `artifacts/query-results.log`.

### Automation

- **26 test cases** (including parametrization) using Pytest + Playwright with the Page Object Model.
- Session-scoped browser fixture and per-test isolated contexts; explicit waits instead of `sleep`.
- Markers (`smoke`, `negative`, `calculation`, `regression`, `ui`) and a CI pipeline.
- The first run had four failures; their causes and fixes are documented in `05_Automation/README.md`.

### Logs and Performance

- 30+ KQL queries: finding 5xx responses, slow requests, tracing by `trace.id`, and 401 spikes.
- Incident investigation: timeline, cascading failure `payments → orders → gateway`, hypothesis, and nine recommendations.
- Locust: actual run with 10 virtual users for 30 s: 123 requests, zero failures, p95 500 ms, 4.23 req/s; HTML report in `artifacts/`.

### BDD, Exploratory Testing, and Data

- Three Gherkin features (`login`, `cart`, `checkout`) with `Scenario Outline` and `@known-bug` tags, mapped to automated tests.
- Charter-based exploratory session: SFDCPOTI heuristics, timeline of findings, reflection, and checklist updates.
- Standard-library test data generator with a fixed seed: JSON for the API and SQL INSERT statements for the database.

### Accessibility, Mobile, and Reporting

- axe-core 4.10.2: actual audit of two pages, 0 violations; false finding BUG-009 closed as Not a Bug.
- Mobile: five device profiles, four actually exercised; tap scenarios, orientation changes, and complete mobile checkout.
- Found **BUG-010** (touch targets of 20 / 34 / 41 px instead of 44); suspected overlap (**BUG-007**) was disproved by measurements and closed as Not a Bug.
- Twelve mobile tests are marked xfail. These are not hidden failures: each references BUG-010, and pytest will produce XPASS after a fix.
- **Nine actual screenshots** at 1920×1080 and 390×844: login, catalog, cart, order overview with correct $10.79 total, accepted postal code `abc`, and the 20×20 px touch target measurement.
- `Reports/dashboard.html` collects metrics from logs and displays an evidence gallery.
- `Reports/Test_Summary_Report.md` — run metrics and a justified **conditional Go** verdict.
- `Reports/Defect_Analysis.md` — defect distribution and fix priorities.
- `Reports/Traceability_Matrix.md` — requirements ↔ test cases ↔ bugs ↔ automation ↔ API ↔ SQL, plus five explicitly documented coverage gaps.
- `Reports/Working_Process.md` — my approach to requirements, developers, and defects.
- `Reports/dashboard.html` — a live dashboard generated from log metrics (`generate_dashboard.py`).

### Actual Runs

| Artifact | First run | Final result |
| :--- | :--- | :--- |
| Pytest | `pytest-first-run.log` — 4 failed, 22 passed | `pytest-run.log` — 26 passed |
| Newman | `newman-first-run.log` — 5 failed, 31 assertion | `newman-run.log` — 0 failed, 32 assertion |
| SQL | — | `query-results.log` — 26 queries without errors |
| Locust | — | 123 requests, 0 failures, p95 500 ms |
| axe-core | — | 0 violations on 2 pages |
| Data generator | — | 10 customers, 10 products, 5 bookings |
| Mobile tests | `mobile-first-run.log` — 4 failed, 20 passed | `mobile-run.log` — 20 passed, 12 xfailed |
| Mobile data generator | — | 5 profiles, 5 networks, 4 locales |

Both initial logs are retained intentionally to demonstrate actual debugging, not only an ideal result.

---

## 🚀 Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/l0s33r/QA-Portfolio.git
cd QA-Portfolio

# 2. Automated tests
cd 05_Automation
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
playwright install chromium
pytest -m smoke

# 3. API testing (Newman)
npm install -g newman
cd ../03_API_Testing
newman run Demo_API.postman_collection.json \
  -e Demo_API.postman_environment.json

# 4. Performance testing
cd ../07_Performance_Testing
pip install locust
locust -f locustfile.py --host=https://restful-booker.herokuapp.com

# 5. Local SQL checks (without MySQL)
cd ../04_SQL
python run_checks.py > artifacts/query-results.log

# 6. Accessibility
cd ../11_Accessibility
python axe_check.py

# 7. Generate test data
cd ../10_Test_Data
python generate_data.py

# 8. Mobile testing
cd ../12_Mobile_Testing
python generate_mobile_data.py
python -m pytest

# 9. Screenshot evidence and live dashboard
cd ../13_Evidence
python capture_evidence.py
cd ../Reports
python generate_dashboard.py
```

---

## 🖼 Visual Evidence

Actual run screenshots are in [13_Evidence](./13_Evidence/artifacts) alongside the capture manifest (`capture-manifest.json`). Selected examples:

| Catalog (desktop 1920×1080) | Checkout after removing an item (desktop) |
|---|---|
| ![Sauce Demo — catalog](13_Evidence/artifacts/03_catalog_1920x1080.png) | ![Sauce Demo — checkout](13_Evidence/artifacts/05_checkout_after_remove_1920x1080.png) |

| Catalog (mobile 390×844) | Touch target below WCAG guidance (mobile) |
|---|---|
| <img src="13_Evidence/artifacts/08_mobile_catalog_390x844.png" width="300" alt="Sauce Demo — mobile catalog"> | <img src="13_Evidence/artifacts/09_bug010_touch_target_390x844.png" width="300" alt="BUG-010 — small touch target"> |

Additional screenshots (login, validation, cart, order completion, BUG-006) are in [13_Evidence/artifacts](./13_Evidence/artifacts). Each file is described in the section README.

## 🚀 Publishing and CI Schedule

- **GitHub Pages (planned, not enabled yet):** publish static assets from `Reports/` (`dashboard.html` + `dashboard-data.json`) and the `13_Evidence/artifacts` gallery using a separate Pages workflow (artifact limited to those directories, without secrets or test source files). A link to the live dashboard will appear here after enabling it.
- **CI schedule:** `automation-ci.yml` runs on push/PR for affected paths and weekly (Monday, 06:00 UTC, `schedule.cron`) to keep badges and artifacts fresh even without code changes.
- **Dependabot branches:** at the time of documentation, nine major update branches were open (GitHub Actions `checkout-7`, `setup-node-7`, `setup-python-7`, `upload-artifact-7`, `cache-6`, and pip dependencies `mypy`/`playwright`/`pytest`/`ruff`), plus the service branch `agent/account1/portfolio-improvements`. They intentionally remain unmerged because major bumps need dedicated workflow runs before merging.

## 💡 Practical Tips

Lessons from my experience that may help you get started faster:

**1. Inspect DevTools before writing a locator**

Do not guess an element's `data-test` or class. Open DevTools, locate the element, inspect the actual DOM, and only then write the selector. This saves hours of timeout debugging.

**2. Keep the first failing log next to the final one**

Do not delete the error log after fixing a test. The first log shows what went wrong, and the final one shows the result of the fix. This helps both you and anyone reading the code months later.

**3. Do not store passwords in code**

Move credentials into environment variables (see `.env.example`). Even for demo sites, this prevents accidental leaks to public repositories.

**4. Use `xfail(strict=True)` for known bugs**

When a known bug is not fixed yet, mark its test `xfail(strict=True)`. Once the developers fix the bug, the test will fail with `XPASS`, signaling that the marker can be removed. This is more transparent than deleting the test or leaving it failing.

**5. Automate code quality checks**

Set up `ruff` and `mypy` before the first commit. CI should catch a variable name typo before code review. I added `pre-commit` and a separate workflow to automate the checks.

**6. Device emulation is sufficient to get started**

You do not need to buy real iPhones and Android devices immediately. Playwright's device emulation covers most mobile scenarios. Add real devices via Appium when gesture, biometric, or interruption testing (calls, notifications) is required.

---

## 📊 Portfolio Metrics

| Artifact | Count |
| :--- | :---: |
| Checklist checks | 60+ |
| Test cases | 14 |
| Test design techniques | 7 |
| Bug reports | 10 |
| Postman requests | 15 |
| API test cases | 17 |
| SQL queries | 26 |
| Automated tests (including parametrization) | 26 |
| KQL queries | 30+ |
| Locust scenarios | 4 |
| Gherkin features | 3 |
| Exploratory sessions | 1 |
| Generated data records | 25 |
| Pages in axe audit | 2 |
| Reports in `Reports/` | 5 |
| Screenshot evidence | 9 |
| Mobile profiles | 5 |
| Mobile test cases | 32 (8 × 4 profiles) |
| GitHub Actions jobs | 5 |
| Pre-commit code checks | ruff |
| Automated dependency updates | Dependabot (weekly) |

---

## 🗂 Reviewer Guide

| Question | Where to Look |
| :--- | :--- |
| Test cases and coverage | `01_Test_Documentation/Test_Cases.md`, `01_Test_Documentation/Checklist.md` |
| Bugs and priorities | `02_Bug_Reports/Bug_Reports.md` |
| API tests | `03_API_Testing/Demo_API.postman_collection.json`, `03_API_Testing/API_Test_Cases.md` |
| SQL and data anomalies | `04_SQL/Queries.sql`, `04_SQL/artifacts/query-results.log` |
| UI automation | `05_Automation/tests/`, `05_Automation/artifacts/pytest-run.log` |
| Logs and incident investigation | `06_Logs_Analysis/Log_Analysis_Report.md` |
| Performance | `07_Performance_Testing/locustfile.py`, `07_Performance_Testing/artifacts/` |
| BDD | `08_BDD_Features/*.feature` |
| Accessibility | `11_Accessibility/axe_check.py`, `11_Accessibility/artifacts/axe-results.json` |
| Mobile | `12_Mobile_Testing/test_mobile.py`, `12_Mobile_Testing/artifacts/mobile-run.log` |
| Dashboard and metrics | `Reports/dashboard.html`, `Reports/Test_Summary_Report.md` |
| Release decision | `Reports/Test_Summary_Report.md` (conditional Go) |
| Screenshot evidence | `13_Evidence/artifacts/` |
| Automated code checks | `.github/workflows/pre-commit.yml` |
| Dependencies | `.github/dependabot.yml` |

Actual logs from the initial and final runs are retained intentionally. They show debugging rather than only an ideal result.
Credentials are not stored in the repository (see `.env.example` and the Security section).

## 📝 Note

All data in the repository is anonymized or obtained from public sources: the [Sauce Demo](https://www.saucedemo.com) demo application, the public [Restful-Booker](https://restful-booker.herokuapp.com) API, synthetic logs, and a test database. No actual commercial data or accounts are used.

## 🔐 Security

No real credentials are stored in the repository. The Sauce Demo password and usernames are read from environment variables with defaults (`05_Automation/config.py`, `11_Accessibility/axe_check.py`). See `.env.example` for sample configuration; `.env` is listed in `.gitignore` and is not committed.

**License:** [MIT](./LICENSE), 2026.
