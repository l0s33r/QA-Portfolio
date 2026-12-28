# Quality Lab — reproducible inventory QA

A deliberately small test target lets the portfolio demonstrate how quality is
evaluated across the API, browser and persistent state instead of relying on a
shared public demo. It uses synthetic catalog data, a live threaded HTTP server,
SQLite transactions, and a small accessible form. No production accounts,
external services or secrets are needed during a run.

## Requirements and test layers

- [Business requirements and priorities](contracts/requirements.json) describe
  the risks independently of the implementation.
- [HTTP response contract](contracts/api-contract.json) defines operations,
  allowed statuses and strict JSON Schema 2020-12 shapes.
- [API tests](tests/test_api.py) perform actual HTTP requests; database checks
  use separate read-only queries rather than application helper methods.
- [Browser tests](tests/test_ui.py) use real Playwright Chromium, not mocked
  network responses; they verify persisted results and adverse state changes.
- [Test strategy](TEST_STRATEGY.md) links requirement IDs to cases, explains
  expected results, failure criteria and remaining gaps.
- [Gate](release_gate.py) derives a decision from JUnit, including requirement
  properties attached by the pytest collector.

## Running

From this directory, with Python 3.12:

~~~bash
python -m venv .venv
# Activate the venv using your platform's shell command.
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m pytest tests --artifact-dir=test-results --junitxml=test-results/junit.xml
python performance_probe.py --requests 100 --workers 8 --output test-results/performance.json
python release_gate.py --junit test-results/junit.xml --probe test-results/performance.json --output test-results
~~~

- Use a locally installed compatible Chromium explicitly with
  `--browser-executable=/path/to/chromium` if the packaged browser is unavailable.
  The official CI uses Playwright's bundled Chromium.
- Run Python-only investigations with `pytest tests -m "not ui"`. This is
  intentionally **not a complete release check**; browser requirements remain uncovered.
- To focus on a failure, use a specific node ID, e.g.
  `pytest tests/test_api.py::test_two_buyers_competing_for_last_unit -vv`.
- Generated output stays in test-results/ and is ignored by Git; CI retains the
  actual run artifacts for 14 days.

## Explore manually

Start the fixture in a new disposable directory. The database must not exist.

~~~bash
python -m qa_lab --database demo.sqlite --log demo-requests.jsonl --port 8000
~~~

Open http://127.0.0.1:8000. Select a product and reserve a quantity,
then cancel. An API client can exercise the same service:

~~~bash
curl -i http://127.0.0.1:8000/api/products
curl -i http://127.0.0.1:8000/api/orders \
  -H 'Authorization: Bearer qa-alice' -H 'Idempotency-Key: demo-001' \
  -H 'Content-Type: application/json' \
  -d '{"sku":"HEADPHONES","quantity":2}'
~~~

The tokens qa-alice and qa-bob are public synthetic identities used only on
loopback. They intentionally do not represent a production authentication flow.
The create response's Location header identifies the order. A repeat using the
same key and payload returns the existing order; a conflicting payload returns 409.

## Bounded performance observation

~~~bash
python performance_probe.py --requests 100 --workers 8 --output test-results/performance.json
~~~

The probe creates a separate disposable local fixture, issues only catalog
reads, validates each response and reports successful-request nearest-rank
p50/p95/p99, maximum latency, error rate and requests/second. It has hard
bounds (≤1000 reads, ≤32 workers). No latency SLA gate is asserted across
uncontrolled developer/CI hardware. Failures or unexpected data are errors.

## Evidence

Actual CI artifacts, available from the [quality workflow](https://github.com/l0s33r/QA-Portfolio/actions/workflows/quality-lab.yml):

| Output | Purpose |
|---|---|
| junit.xml | Per-case outcome, runtime, requirement identifiers |
| release-gate.json / release-gate.md | Calculated total and requirement outcomes; GO or NO-GO |
| cases/*/requests.jsonl | Request ID, endpoint, status, duration, error category |
| cases/*/failure.png | Screenshot on failed browser assertion |
| cases/*/trace.zip | Playwright DOM snapshots, actions and request context on failure |
| cases/*/browser-console.txt | Browser errors and console messages on failure |
| performance.json | Bounded local latency and throughput observation |

Never commit generated databases or private traces. Browser traces and request
logs can contain user data in a real system; this fixture uses synthetic inputs only.

## Boundaries

The service is loopback-only and intentionally lacks production authentication,
payment providers, web security hardening, real-time stock feeds and deployment
configuration. It is a test target, not a portfolio claim about a production
inventory system.
