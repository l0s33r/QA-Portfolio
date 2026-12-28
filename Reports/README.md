# Reporting

| File | Purpose |
| :--- | :--- |
| `Test_Summary_Report.md` | Run results, metrics, release decision |
| `Defect_Analysis.md` | Defect distribution, prioritization, observations |
| `Traceability_Matrix.md` | Requirements ↔ test cases ↔ bugs ↔ automation ↔ API ↔ SQL |
| `Working_Process.md` | How I work with requirements, developers, and defects |
| `generate_dashboard.py` | Collect metrics from actual logs |
| `dashboard-data.json` | Machine-readable metrics (generator output) |
| `dashboard.html` | Standalone HTML dashboard with charts and a screenshot gallery |

## Dashboard

Open `dashboard.html` in a browser; no external libraries are needed.
The data is taken from run logs rather than entered manually:

```bash
python generate_dashboard.py
```

The generator reads:

- `05_Automation/artifacts/pytest-run.log`
- `03_API_Testing/artifacts/newman-run.log`
- `04_SQL/artifacts/query-results.log`
- `07_Performance_Testing/artifacts/locust-results_stats.csv`
- `11_Accessibility/artifacts/axe-results.json`
- `12_Mobile_Testing/artifacts/mobile-run.log`
- `02_Bug_Reports/Bug_Reports.md`
- `13_Evidence/artifacts/*.png`

Rerun the generator after any new test run to update the figures automatically.
