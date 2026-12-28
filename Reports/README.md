# Reporting & evidence

| File | Purpose |
|---|---|
| Portfolio_Audit.md | Specific false-green/safety defects discovered in repository review, changes and verification |
| Test_Summary_Report.md | Historical demo exercise report (not current release authority) |
| Defect_Analysis.md | Historical severity, status and prioritization |
| Traceability_Matrix.md | Historical test design mapping |
| Working_Process.md | Example QA collaboration and defect lifecycle |
| dashboard-data.json / dashboard.html | Generated snapshot of tracked historical evidence, including actual missing/failed outcomes |

Open dashboard.html locally or run:

~~~bash
python Reports/generate_dashboard.py
~~~

The dashboard reads tracked UI, API, SQL, mobile, load, axe, defects and
screenshots. The evidence may be old; it is explicitly **not live CI**. If a
file is missing or unparsable, the metric is shown as unavailable.

Current automated evidence, requirement coverage and the computed GO/NO-GO
decision are attached to the [deterministic quality gate](https://github.com/l0s33r/QA-Portfolio/actions/workflows/quality-lab.yml).
See [Quality Lab](../14_Quality_Lab) for the exact reproducible commands.
