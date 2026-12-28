"""Independent per-test database, live HTTP socket, and browser diagnostics."""

from __future__ import annotations

import hashlib
import re
import threading
from dataclasses import dataclass
from pathlib import Path

import pytest
import requests
from playwright.sync_api import sync_playwright

from qa_lab.service import LabServer, initialize


def pytest_addoption(parser):
    parser.addoption(
        "--artifact-dir", default="test-results", help="JUnit/diagnostic output folder"
    )
    parser.addoption(
        "--browser-executable",
        default=None,
        help="Optional locally installed Chromium executable",
    )


def pytest_collection_modifyitems(items):
    for item in items:
        requirements = {
            requirement
            for marker in item.iter_markers(name="requirement")
            for requirement in marker.args
        }
        for requirement in sorted(requirements):
            item.user_properties.append(("requirement", requirement))


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    result = yield
    report = result.get_result()
    setattr(item, f"report_{report.when}", report)


@pytest.fixture
def diagnostics(request, pytestconfig):
    base = Path(pytestconfig.getoption("--artifact-dir")).resolve()
    nodeid = request.node.nodeid
    suffix = hashlib.sha256(nodeid.encode()).hexdigest()[:10]
    name = re.sub(r"[^A-Za-z0-9_.-]", "-", request.node.name)[:68]
    directory = base / "cases" / f"{name}-{suffix}"
    directory.mkdir(parents=True, exist_ok=True)
    return directory


@dataclass(frozen=True)
class Target:
    url: str
    database: Path
    log: Path

    def request(self, method: str, path: str, **kwargs):
        return requests.request(method, self.url + path, timeout=8, **kwargs)


@pytest.fixture
def target(tmp_path, diagnostics):
    database = tmp_path / "inventory.sqlite"
    log = diagnostics / "requests.jsonl"
    log.write_text("", encoding="utf-8")
    initialize(database)
    server = LabServer(database, log)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield Target(server.url, database, log)
    finally:
        server.shutdown()
        server.server_close()
        thread.join(3)
        assert not thread.is_alive(), "fixture HTTP server did not stop"


@pytest.fixture(scope="session")
def browser(pytestconfig):
    with sync_playwright() as playwright:
        instance = playwright.chromium.launch(
            headless=True,
            executable_path=pytestconfig.getoption("--browser-executable"),
        )
        try:
            yield instance
        finally:
            instance.close()


@pytest.fixture
def page(browser, diagnostics, request):
    context = browser.new_context(viewport={"width": 1280, "height": 800})
    context.tracing.start(screenshots=True, snapshots=True, sources=True)
    tab = context.new_page()
    console: list[str] = []
    tab.on("console", lambda message: console.append(f"{message.type}: {message.text}"))
    tab.on("pageerror", lambda error: console.append(f"pageerror: {error}"))
    try:
        yield tab
    finally:
        report = getattr(request.node, "report_call", None)
        failed = report is not None and report.failed
        try:
            if failed:
                try:
                    tab.screenshot(
                        path=str(diagnostics / "failure.png"),
                        full_page=True,
                        timeout=1500,
                    )
                except (
                    Exception
                ) as exc:  # diagnostics must not hide the original failure
                    console.append(f"screenshot error: {exc}")
                context.tracing.stop(path=str(diagnostics / "trace.zip"))
                (diagnostics / "browser-console.txt").write_text(
                    "\n".join(console), encoding="utf-8"
                )
            else:
                context.tracing.stop()
        finally:
            context.close()
