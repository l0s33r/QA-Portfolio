"""Negative checks for the report gate itself, not application coverage."""

import json
import xml.etree.ElementTree as ET

import pytest

from release_gate import apply_probe, outcomes


@pytest.fixture
def definitions(tmp_path):
    path = tmp_path / "requirements.json"
    path.write_text(
        json.dumps(
            [
                {"id": "REQ-1", "priority": "P0", "title": "Critical rule"},
                {"id": "REQ-2", "priority": "P1", "title": "Secondary rule"},
            ]
        )
    )
    return path


def report(tmp_path, tests):
    root = ET.Element("testsuites")
    suite = ET.SubElement(root, "testsuite")
    for name, requirement, state in tests:
        case = ET.SubElement(suite, "testcase", name=name)
        props = ET.SubElement(case, "properties")
        ET.SubElement(props, "property", name="requirement", value=requirement)
        if state:
            ET.SubElement(case, state)
    path = tmp_path / "report.xml"
    ET.ElementTree(root).write(path)
    return path


@pytest.mark.diagnostic
def test_gate_accepts_all_passed_and_covered(tmp_path, definitions):
    junit = report(tmp_path, [("a", "REQ-1", ""), ("b", "REQ-2", "")])
    data = outcomes(junit, definitions)
    assert data["decision"] == "GO"
    assert data["total"] == data["passed"] == 2


@pytest.mark.diagnostic
@pytest.mark.parametrize("state", ["failure", "error", "skipped"])
def test_gate_blocks_nonpassing_case(tmp_path, definitions, state):
    junit = report(tmp_path, [("a", "REQ-1", ""), ("b", "REQ-2", state)])
    data = outcomes(junit, definitions)
    assert data["decision"] == "NO-GO"
    assert data["uncovered_requirements"] == ["REQ-2"]


@pytest.mark.diagnostic
def test_gate_detects_empty_or_incomplete_report(tmp_path, definitions):
    junit = report(tmp_path, [])
    assert outcomes(junit, definitions)["decision"] == "NO-GO"
    junit = report(tmp_path, [("a", "REQ-1", "")])
    assert outcomes(junit, definitions)["uncovered_requirements"] == ["REQ-2"]


@pytest.mark.diagnostic
def test_gate_detects_unknown_requirement(tmp_path, definitions):
    junit = report(
        tmp_path, [("a", "REQ-1", ""), ("b", "REQ-2", ""), ("c", "WRONG", "")]
    )
    result = outcomes(junit, definitions)
    assert result["decision"] == "NO-GO"
    assert result["unknown_requirements"] == ["WRONG"]


@pytest.mark.diagnostic
def test_requested_probe_evidence_cannot_be_missing_or_failed(tmp_path):
    result = {"decision": "GO"}
    apply_probe(result, tmp_path / "missing.json")
    assert result["decision"] == "NO-GO"
    path = tmp_path / "probe.json"
    path.write_text(json.dumps({"requests": 10, "failures": 1}))
    result = {"decision": "GO"}
    apply_probe(result, path)
    assert result["decision"] == "NO-GO"
    assert result["performance"]["status"] == "failed"
    path.write_text(json.dumps({"requests": 10, "failures": 0}))
    result = {"decision": "GO"}
    apply_probe(result, path)
    assert result["decision"] == "GO"
