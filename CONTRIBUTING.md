# Contributing

A short guide for anyone adding a test, updating run artifacts, or changing the QA Portfolio repository.

## Before You Start

1. Create a branch from `main`, e.g. `feature/change-description`.
2. Work only on your branch; do not mix other people's changes with your own.
3. Before committing, check `git status` to avoid including unrelated files.

## Adding a Test

- **UI (Playwright/Pytest):** `05_Automation/tests/test_*.py`; use the Page Object Model from `05_Automation/pages/`, fixtures from `05_Automation/conftest.py`, and markers from `05_Automation/pytest.ini`.
- **Mobile:** `12_Mobile_Testing/test_mobile.py`; use the `mobile_page` fixture from `12_Mobile_Testing/conftest.py` (tuple `page, profile`).
- **API (Newman):** requests in `03_API_Testing/Demo_API.postman_collection.json`, environment in `Demo_API.postman_environment.json`.
- **SQL:** queries in `04_SQL/Queries.sql`, execution via `04_SQL/run_checks.py`.
- New tests must pass an actual run before committing.

## Updating Run Artifacts

Actual run logs (`.log`) are intentionally committed (see `.gitignore` and negation rules `!.../*.log`).

- **UI:** `cd 05_Automation && pytest` → `artifacts/pytest-run.log`.
- **API:** `newman run ... --reporter-junit-export ...` → `artifacts/newman-run.log`.
- **SQL:** `cd 04_SQL && python run_checks.py > artifacts/query-results.log`.
- **Mobile:** `cd 12_Mobile_Testing && python generate_mobile_data.py && python -m pytest` → `artifacts/mobile-run.log`.
- **Accessibility:** `cd 11_Accessibility && python axe_check.py` → `artifacts/axe-results.json`.
- **Dashboard:** `cd Reports && python generate_dashboard.py` → `dashboard.html` + `dashboard-data.json`.
- **Screenshots:** `cd 13_Evidence && python capture_evidence.py` → `artifacts/*.png`.

Do not overwrite artifacts without an actual run. The first and final logs remain as evidence of debugging.

## Security

Real secrets are not stored in the repository. Sauce Demo credentials are configured in `.env`
(see `.env.example`). Do not commit `.env` or add passwords to the code.

## Pre-commit Checks

```bash
# 05_Automation
cd 05_Automation
pip install -r requirements.txt
ruff check . && ruff format --check . && mypy .
pytest

# Repository root
cd ..
python -m pytest tests/
```

## Committing

- Write meaningful commit messages in English.
- Do not commit `.env`, `.venv`, `__pycache__`, `.pytest_cache`, or `.ruff_cache`.
- Create commits only at the repository owner's explicit request.
