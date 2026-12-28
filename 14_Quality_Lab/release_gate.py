"""Derive a traceable release decision from actual JUnit output.

A missing/invalid report, failed case, skip, or uncovered requirement blocks
the gate. Counts are taken from testcase elements, not hard-coded badges.
"""

from __future__ import annotations

import argparse
import json
import xml.etree.ElementTree as ET
from pathlib import Path

REQUIREMENTS = Path(__file__).parent / "contracts" / "requirements.json"


def outcomes(junit: Path, requirements: Path = REQUIREMENTS) -> dict:
    items = json.loads(requirements.read_text(encoding="utf-8"))
    required = {item["id"]: item for item in items}
    if not required or len(required) != len(items):
        raise ValueError("Invalid or duplicate requirement definitions.")
    root = ET.parse(junit).getroot()
    if root.tag not in {"testsuites", "testsuite"}:
        raise ValueError("Expected JUnit testsuite(s).")
    cases = list(root.iter("testcase"))
    result = {
        "total": len(cases),
        "passed": 0,
        "failed": 0,
        "errors": 0,
        "skipped": 0,
        "requirements": {
            req: {
                "priority": data["priority"],
                "title": data["title"],
                "cases": [],
                "passed": 0,
            }
            for req, data in required.items()
        },
        "unknown_requirements": [],
    }
    for case in cases:
        if case.find("error") is not None:
            result["errors"] += 1
            status = "error"
        elif case.find("failure") is not None:
            result["failed"] += 1
            status = "failed"
        elif case.find("skipped") is not None:
            result["skipped"] += 1
            status = "skipped"
        else:
            result["passed"] += 1
            status = "passed"
        name = f"{case.get('classname', '?')}::{case.get('name', '?')}"
        tags = {
            prop.get("value")
            for prop in case.findall("./properties/property")
            if prop.get("name") == "requirement"
        }
        for req in sorted(tags, key=str):
            if req not in required:
                result["unknown_requirements"].append(str(req))
                continue
            detail = result["requirements"][req]
            detail["cases"].append({"name": name, "status": status})
            detail["passed"] += int(status == "passed")
    uncovered = [
        req for req, detail in result["requirements"].items() if detail["passed"] == 0
    ]
    result["uncovered_requirements"] = uncovered
    result["decision"] = (
        "GO"
        if cases
        and result["passed"] == result["total"]
        and not uncovered
        and not result["unknown_requirements"]
        else "NO-GO"
    )
    return result


def apply_probe(result: dict, path: Path) -> None:
    """Fail closed when the requested performance evidence is missing or invalid."""
    try:
        measurement = json.loads(path.read_text(encoding="utf-8"))
        requests, failures = measurement["requests"], measurement["failures"]
        if (
            type(requests) is not int
            or requests < 1
            or type(failures) is not int
            or not 0 <= failures <= requests
        ):
            raise ValueError("Invalid performance report counts.")
        result["performance"] = {
            "requests": requests,
            "failures": failures,
            "status": "passed" if failures == 0 else "failed",
        }
        if failures:
            result["decision"] = "NO-GO"
    except (OSError, ValueError, KeyError, TypeError) as exc:
        result["performance"] = {"status": "unavailable", "error": str(exc)}
        result["decision"] = "NO-GO"


def render(result: dict) -> str:
    lines = [
        "# Deterministic QA release gate",
        "",
        f"**Decision: {result['decision']}**",
        "",
    ]
    if "error" in result:
        return "\n".join(
            lines + [f"Report unavailable or invalid: {result['error']}", ""]
        )
    lines += [
        f"Cases: {result['total']} · passed: {result['passed']} · failed: {result['failed']} · "
        f"errors: {result['errors']} · skipped: {result['skipped']}",
        "",
        "| Requirement | Priority | Passing / observed |",
        "|---|---|---:|",
    ]
    lines += [
        f"| {req} — {detail['title']} | {detail['priority']} | {detail['passed']}/{len(detail['cases'])} |"
        for req, detail in result["requirements"].items()
    ]
    if "performance" in result:
        lines += [
            "",
            "Local performance observation: " + result["performance"]["status"],
        ]
    if result["uncovered_requirements"]:
        lines += ["", "Uncovered: " + ", ".join(result["uncovered_requirements"])]
    if result["unknown_requirements"]:
        lines += [
            "",
            "Unknown requirement IDs: " + ", ".join(result["unknown_requirements"]),
        ]
    lines += [
        "",
        "Scope: local fixture only. External demo availability is not a release criterion.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--junit", required=True, type=Path)
    parser.add_argument(
        "--output", required=True, type=Path, help="JSON and Markdown output directory"
    )
    parser.add_argument(
        "--probe", type=Path, help="Require the actual local performance JSON report"
    )
    args = parser.parse_args()
    try:
        result = outcomes(args.junit)
    except (OSError, ET.ParseError, ValueError, KeyError, TypeError) as exc:
        result = {"decision": "NO-GO", "error": str(exc)}
    if args.probe is not None:
        apply_probe(result, args.probe)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "release-gate.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    summary = render(result)
    (args.output / "release-gate.md").write_text(summary, encoding="utf-8")
    print(summary)
    return 0 if result["decision"] == "GO" else 1


if __name__ == "__main__":
    raise SystemExit(main())
