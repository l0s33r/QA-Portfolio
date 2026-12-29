**English** · [Русский](README.ru.md) · [Five-minute QA/SQL evidence map](REVIEW.md)

<p align="center">
  <img src="assets/qa-portfolio.svg" alt="QA Portfolio — risk-based and cross-layer testing" width="920">
</p>

<p align="center">
  <a href="https://github.com/l0s33r/QA-Portfolio/actions/workflows/quality-lab.yml"><img src="https://github.com/l0s33r/QA-Portfolio/actions/workflows/quality-lab.yml/badge.svg" alt="Deterministic quality gate"></a>
  <a href="https://github.com/l0s33r/QA-Portfolio/actions/workflows/pre-commit.yml"><img src="https://github.com/l0s33r/QA-Portfolio/actions/workflows/pre-commit.yml/badge.svg" alt="Code quality"></a>
  <img src="https://img.shields.io/badge/Python-3.12-808088?style=flat-square" alt="Python">
  <img src="https://img.shields.io/badge/API-JSON_Schema-853a4d?style=flat-square" alt="API contract testing">
  <img src="https://img.shields.io/badge/UI-Playwright-808088?style=flat-square" alt="Playwright">
  <img src="https://img.shields.io/badge/Data-SQLite-853a4d?style=flat-square" alt="SQL">
</p>

# QA Engineer Portfolio | Software Testing & Test Automation

Practical quality engineering exercises by **los33r**, covering risk-based test
design, manual and exploratory testing, Python/Pytest automation, REST API
contract testing, Playwright UI automation, SQL data integrity, mobile,
accessibility, performance, CI/CD, incident diagnostics and release reporting.

All targets are public demo applications or disposable synthetic fixtures.
This repository demonstrates skills and reasoning; it does not claim production
employment history, commercial release authority or real customer data.

## Start here — reviewer path

| Time | What to examine | Evidence |
|---|---|---|
| 2 min | Risk model, independent contract and current CI | [Quality Lab](14_Quality_Lab), [workflow results](https://github.com/l0s33r/QA-Portfolio/actions/workflows/quality-lab.yml) |
| 5 min | Idempotency, oversell race, transaction rollback and ownership | [API / SQL cases](14_Quality_Lab/tests/test_api.py), [contract](14_Quality_Lab/contracts/api-contract.json) |
| 5 min | Browser ↔ HTTP ↔ database assertions, stale inventory error | [UI cases](14_Quality_Lab/tests/test_ui.py), [diagnostic fixtures](14_Quality_Lab/tests/conftest.py) |
| 5 min | Release gate with real JUnit outcomes and traceability | [Gate](14_Quality_Lab/release_gate.py), [strategy](14_Quality_Lab/TEST_STRATEGY.md) |
| 5 min | SQL result assertions and safe test-data setup | [Data oracle](04_SQL/Expected_Results.json), [regression tests](tests/test_helpers.py) |
| 5 min | Defect triage and historical observations | [Bug reports](02_Bug_Reports/Bug_Reports.md), [audit findings](Reports/Portfolio_Audit.md), [evidence](13_Evidence) |

## 01 / Deterministic cross-layer Quality Lab

The centerpiece is an inventory reservation test target with HTTP, a browser UI
and SQLite. Every test gets its own database and live loopback server, with
independent expectations and an explicit fixture contract.

~~~mermaid
flowchart LR
    R["Requirements & risks"] --> C["Independent JSON Schema"]
    R --> T["Pytest cases"]
    C --> T
    T --> A["HTTP API"]
    T --> B["Playwright browser"]
    A --> S["Local reservation fixture"]
    B --> S
    S --> DB["Isolated SQLite"]
    T --> O["Independent SQL oracle"]
    DB --> O
    T --> J["JUnit + request events + failure traces"]
    J --> G["Release gate GO / NO-GO"]
~~~

| Risk | How it is tested |
|---|---|
| Unauthorized access | Missing credentials, other owner's view/cancel, owner-scoped idempotency |
| Invalid or hostile input | Quantity boundaries 0/1/5/6, type confusion, unexpected fields, malformed/duplicate-key JSON, wrong media type, oversized body |
| Double reservation | Replayed request, conflicting key, concurrent same-key requests |
| Oversell | Two clients race for the final unit; exactly one wins; reconcile inventory in SQL |
| Inconsistent writes | Inject a real failing database trigger; HTTP failure must roll back stock |
| False UI confirmation | Browser stale-stock case after an independent API reservation; actual error visible |
| Unverifiable result | Strict JUnit gate, requirement coverage, correlation ID, failure screenshot, trace and console evidence |

Full details: [execution guide](14_Quality_Lab/README.md) · [requirements](14_Quality_Lab/contracts/requirements.json) · [risk-based strategy](14_Quality_Lab/TEST_STRATEGY.md).

### Run locally

Requires Python 3.12 and Chromium installed by Playwright.

~~~bash
git clone https://github.com/l0s33r/QA-Portfolio.git
cd QA-Portfolio/14_Quality_Lab
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m pytest tests --artifact-dir=test-results --junitxml=test-results/junit.xml
python performance_probe.py --requests 100 --workers 8 --output test-results/performance.json
python release_gate.py --junit test-results/junit.xml --probe test-results/performance.json --output test-results
~~~

The local gate does not depend on Sauce Demo, Restful-Booker or CDNs during the
test run. Dependencies and browser binary are installed beforehand.
Do not substitute a no-UI subset and call it a complete release check.

Current reports are GitHub Actions artifacts (JUnit, Markdown/JSON release
decision, JSONL request events and traces for failed browser scenarios).
The workflow summary presents measured requirement outcomes rather than a
hand-entered success percentage.

## 02 / Data verification and reporting

~~~bash
# From repository root
python 04_SQL/run_checks.py
python 04_SQL/run_checks.py --json
python -m pytest tests/
~~~

The SQL exercise evaluates 26 executable queries against explicit result
expectations, including amount discrepancies, missing payments, cancelled-but-paid
orders and rank ties. The helper regression tests mutate the seed, verifying that
a syntactically successful query can still fail its business oracle.

The existing [evidence dashboard](Reports/dashboard.html) is a **historical**
snapshot of archived logs, not live CI. Missing metrics stay unavailable rather
than becoming zero or a false pass. [Generate it](Reports/generate_dashboard.py)
from the tracked artifacts or inspect the current [quality gate](https://github.com/l0s33r/QA-Portfolio/actions/workflows/quality-lab.yml).

## 03 / Manual, exploratory and external practice

| Capability | Artifact |
|---|---|
| Test plan, checklist, boundary values, decision tables and pairwise | [01 Test documentation](01_Test_Documentation) |
| Jira-style defects, severity/priority, reproducibility | [02 Bug reports](02_Bug_Reports) |
| Postman / Newman read-only public smoke; historical CRUD analysis | [03 API testing](03_API_Testing) |
| JOIN, CTE, window functions, negative data checks | [04 SQL](04_SQL) |
| Page Object Model, smoke/negative/regression, exact money assertions | [05 UI automation](05_Automation) |
| Synthetic service logs, KQL and correlation | [06 Logs analysis](06_Logs_Analysis) |
| Locust private-instance plan; measured local read-only probe | [07 Performance](07_Performance_Testing) |
| Gherkin specifications (not executable BDD suite) | [08 BDD](08_BDD_Features) |
| Exploratory charter and session notes | [09 Exploratory testing](09_Exploratory_Testing) |
| Reproducible edge-case JSON and executable SQL fixtures | [10 Test data](10_Test_Data) |
| Focused axe-core accessibility audit | [11 Accessibility](11_Accessibility) |
| Playwright device emulation; Appium planning only | [12 Mobile](12_Mobile_Testing) |
| Recorded desktop/mobile screenshots with capture manifest | [13 Evidence](13_Evidence) |
| Historical test summary, defect analysis and traceability | [Reports](Reports) |

The original first and final demo logs remain intentionally available. They are
archived observations, not claims that the current public API collection or
product still behaves the same. Public demo API mutations and public load
testing are no longer part of the runnable exercise; write tests and the bounded
read-only performance probe use a disposable local target.

## 04 / CI policy

| Workflow | Trigger | Role |
|---|---|---|
| [Deterministic Quality Gate](.github/workflows/quality-lab.yml) | Push to main / PR / manual | Local HTTP, UI, SQL, fixture checks, evidence, fail-closed release gate |
| [Public Demo Checks](.github/workflows/automation-ci.yml) | Weekly / manual | Advisory external UI, read-only API, mobile and axe. Third-party availability is not a release criterion |
| [Pre-commit](.github/workflows/pre-commit.yml) | Push / PR | Ruff lint and format |

No retries hide functional failures. Each browser case uses a fresh context,
each integration case receives a fresh database, and failures preserve useful
evidence. Known mobile touch-size findings use strict, narrowly typed xfail:
unrelated locator or network failures remain failures and XPASS catches drift.

## 05 / Limitations

- SQLite coverage is real for the fixture; it is not MySQL execution or
  production data validation. Independent MySQL and browser-engine matrices remain future work.
- Mobile checks use device emulation, not physical Android/iOS devices.
- Axe does not prove accessibility conformance. Automated scans complement
  keyboard, manual and assistive technology testing.
- Performance observations are local/historical; no production SLA claims.
- The local inventory app is a test fixture, not a deployable reservation service.

[License: MIT](LICENSE) · [GitHub profile](https://github.com/l0s33r)
