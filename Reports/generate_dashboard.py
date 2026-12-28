"""Render an honest snapshot of tracked historical evidence, not a live status page."""

from __future__ import annotations

import csv
import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(root: Path, path: str) -> str:
    file = root / path
    return file.read_text(encoding="utf-8", errors="replace") if file.exists() else ""


def number(pattern: str, text: str, cast=int):
    match = re.search(pattern, text)
    return cast(match.group(1)) if match else None


def pytest_summary(text: str) -> dict:
    lines = [
        line
        for line in text.splitlines()
        if re.search(
            r"\b(?:\d+ passed|\d+ failed|\d+ errors?|\d+ skipped|\d+ xfailed|\d+ xpassed)\b",
            line,
        )
        and re.search(r"\bin [\d.]+s", line)
    ]
    if not lines:
        return {
            "passed": None,
            "failed": None,
            "errors": None,
            "skipped": None,
            "xfailed": None,
            "xpassed": None,
            "duration_s": None,
        }
    final = lines[-1]

    def count(label):
        return number(r"(\d+)\s+" + label + r"\b", final) or 0

    return {
        "passed": count("passed"),
        "failed": count("failed"),
        "errors": count("errors?"),
        "skipped": count("skipped"),
        "xfailed": count("xfailed"),
        "xpassed": count("xpassed"),
        "duration_s": number(r"\bin ([\d.]+)s", final, float),
    }


def newman_summary(text: str) -> dict:
    def row(label):
        pattern = rf"{label}\s*│\s*(\d+)\s*│\s*(\d+)"
        match = re.search(pattern, text)
        return (int(match.group(1)), int(match.group(2))) if match else (None, None)

    requests, request_failures = row("requests")
    assertions, failed = row("assertions")
    return {
        "requests": requests,
        "request_failures": request_failures,
        "assertions": assertions,
        "failed": failed,
        "avg_ms": number(r"average response time: (\d+)ms", text),
    }


def numeric(value, cast=float):
    try:
        return cast(value)
    except (TypeError, ValueError):
        return None


def collect(root: Path = ROOT) -> dict:
    ui = read(root, "05_Automation/artifacts/pytest-run.log")
    api = read(root, "03_API_Testing/artifacts/newman-run.log")
    sql = read(root, "04_SQL/artifacts/query-results.log")
    mobile = read(root, "12_Mobile_Testing/artifacts/mobile-run.log")
    bugs = read(root, "02_Bug_Reports/Bug_Reports.md")
    axe_raw = read(root, "11_Accessibility/artifacts/axe-results.json")
    aggregate = {}
    stats = root / "07_Performance_Testing/artifacts/locust-results_stats.csv"
    if stats.exists():
        with stats.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                if row.get("Name") == "Aggregated":
                    aggregate = row
    try:
        axe = json.loads(axe_raw) if axe_raw.strip() else None
        if not isinstance(axe, list) or not axe:
            axe = None
        a11y = (
            {
                "violations": sum(len(page["violations"]) for page in axe),
                "passes": sum(page["passes_count"] for page in axe),
                "pages": len(axe),
            }
            if axe is not None
            else {"violations": None, "passes": None, "pages": None}
        )
    except (ValueError, TypeError, KeyError):
        a11y = {"violations": None, "passes": None, "pages": None}
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "scope": "tracked practice evidence; not live CI status",
        "ui": pytest_summary(ui),
        "api": newman_summary(api),
        "sql": {
            "queries": number(r"Queries executed: (\d+)", sql),
            "expectation_failures": number(r"Expectation failures: (\d+)", sql),
        },
        "mobile": pytest_summary(mobile),
        "load": {
            "requests": numeric(aggregate.get("Request Count"), int),
            "failures": numeric(aggregate.get("Failure Count"), int),
            "avg_ms": numeric(aggregate.get("Average Response Time")),
            "p95_ms": numeric(aggregate.get("95%")),
            "rps": numeric(aggregate.get("Requests/s")),
        },
        "a11y": a11y,
        "bugs": {
            "open": len(re.findall(r"^\| BUG-\d+ \|.*\| Open \|$", bugs, re.M))
            if bugs
            else None,
            "closed_not_bug": len(
                re.findall(r"^\| BUG-\d+ \|.*\| Closed \(Not a Bug\) \|$", bugs, re.M)
            )
            if bugs
            else None,
        },
        "screenshots": sorted(
            p.name for p in (root / "13_Evidence/artifacts").glob("*.png")
        ),
    }


def show(value, digits: int | None = None) -> str:
    if value is None:
        return "Unavailable"
    if digits is not None and isinstance(value, (int, float)):
        return f"{value:.{digits}f}"
    return str(value)


def pct(passed, total) -> str:
    if passed is None or total is None or total <= 0:
        return "Unavailable"
    return f"{100 * passed / total:.1f}%"


def summarize_counts(data) -> str:
    return " · ".join(
        f"{show(data[key])} {key}"
        for key in ("passed", "failed", "errors", "skipped", "xfailed", "xpassed")
    )


def render(data: dict) -> str:
    ui, api, sql, mobile = (data[key] for key in ("ui", "api", "sql", "mobile"))
    load, a11y, bugs = (data[key] for key in ("load", "a11y", "bugs"))
    total_api = api["assertions"]
    failed_api = api["failed"]
    api_pass_pct = (
        pct(total_api - failed_api, total_api)
        if total_api is not None and failed_api is not None
        else "Unavailable"
    )
    ui_total = (
        sum(
            ui[key]
            for key in ("passed", "failed", "errors", "skipped", "xfailed", "xpassed")
        )
        if all(
            ui[key] is not None
            for key in ("passed", "failed", "errors", "skipped", "xfailed", "xpassed")
        )
        else None
    )
    cards = [
        ("Historical UI", pct(ui["passed"], ui_total), summarize_counts(ui)),
        (
            "Historical API",
            api_pass_pct,
            f"{show(total_api)} assertions · {show(failed_api)} failed",
        ),
        (
            "SQL expected results",
            show(sql["queries"]),
            f"{show(sql['expectation_failures'])} expectation failures",
        ),
        ("Historical mobile", show(mobile["passed"]), summarize_counts(mobile)),
        (
            "Historical load pilot",
            show(load["requests"]),
            f"{show(load['failures'])} failures · p95 {show(load['p95_ms'], 1)} ms",
        ),
        (
            "Historical axe audit",
            show(a11y["violations"]),
            f"violations on {show(a11y['pages'])} pages",
        ),
    ]
    card_html = "".join(
        f'<section class="card"><h2>{html.escape(title)}</h2><strong>{html.escape(value)}</strong>'
        f"<p>{html.escape(detail)}</p></section>"
        for title, value, detail in cards
    )
    shots = "\n".join(
        f'<figure><img src="../13_Evidence/artifacts/{html.escape(name, quote=True)}" '
        f'alt="{html.escape(name, quote=True)}"><figcaption>{html.escape(name)}</figcaption></figure>'
        for name in data["screenshots"]
    )
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>QA Portfolio — archived evidence dashboard</title>
<style>
:root{{font:16px/1.5 system-ui;color:#e5e4e8;background:#101116}}
*{{box-sizing:border-box}} body{{margin:0}}
header{{padding:2rem max(5vw,1rem);border-bottom:1px solid #3b3b45}}
header p{{color:#b1b1bd}}
main{{max-width:1100px;padding:1.5rem;margin:auto}}
.grid,.gallery{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(220px,100%),1fr));gap:14px}}
.card,figure{{margin:0;border:1px solid #3b3b45;border-radius:10px;background:#1a1a22;padding:1rem}}
.card h2{{font-size:.9rem;text-transform:uppercase;color:#c392a0;letter-spacing:.04em;margin:0}}
.card strong{{font-size:2rem;display:block;margin:.4rem 0}}
.card p,figcaption{{font-size:.9rem;color:#b9b9c2}}
figure img{{width:100%;display:block;border-radius:5px}}
a{{color:#e4a3b6}} code{{font-size:.9em}} .note{{border-left:4px solid #b95f76;padding:.8rem;background:#24202a}}
</style>
<header><h1>QA Portfolio / archived evidence</h1>
<p>Rendered from tracked artifacts at {html.escape(data["generated_at"])} · los33r</p></header>
<main>
<p class="note">This is not a live CI dashboard. Historic demo runs describe their original environment and scope.
Missing or unparsable metrics appear as Unavailable, not zero or 100%.
For current results use <a href="https://github.com/l0s33r/QA-Portfolio/actions/workflows/quality-lab.yml">Deterministic Quality Gate</a>.</p>
<div class="grid">{card_html}</div>
<h2>Historical defect triage</h2>
<p>Open findings: {show(bugs["open"])} · Closed as Not a Bug: {show(bugs["closed_not_bug"])}</p>
<h2>Captured demo screenshots</h2><div class="gallery">{shots}</div>
<h2>Provenance</h2>
<ul>
<li><code>05_Automation/artifacts/pytest-run.log</code></li>
<li><code>03_API_Testing/artifacts/newman-run.log</code> (previous CRUD exercise, not current read-only collection)</li>
<li><code>04_SQL/artifacts/query-results.log</code></li>
<li><code>12_Mobile_Testing/artifacts/mobile-run.log</code></li>
<li><code>07_Performance_Testing/artifacts/locust-results_stats.csv</code></li>
<li><code>11_Accessibility/artifacts/axe-results.json</code></li>
<li><code>02_Bug_Reports/Bug_Reports.md</code> and <code>13_Evidence/artifacts/</code></li>
</ul>
</main></html>
"""


def main() -> None:
    data = collect()
    (ROOT / "Reports" / "dashboard-data.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (ROOT / "Reports" / "dashboard.html").write_text(render(data), encoding="utf-8")
    print("Updated historical evidence snapshot from tracked artifacts.")


if __name__ == "__main__":
    main()
