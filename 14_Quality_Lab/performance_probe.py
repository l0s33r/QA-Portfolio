"""Bounded, read-only local throughput/latency probe. Not a production SLA test."""

from __future__ import annotations

import argparse
import json
import math
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

from qa_lab.service import LabServer, initialize


def percentile(samples: list[float], quantile: float) -> float:
    """Nearest-rank percentile; state this method instead of confusing p95 with max."""
    ordered = sorted(samples)
    return ordered[max(0, math.ceil(len(ordered) * quantile) - 1)]


def run_probe(request_count: int, workers: int) -> dict:
    if (
        not 1 <= request_count <= 1000
        or not 1 <= workers <= 32
        or workers > request_count
    ):
        raise ValueError(
            "Use 1–1000 requests and 1–32 workers not exceeding the request count."
        )
    with tempfile.TemporaryDirectory(prefix="qa-probe-") as temp:
        directory = Path(temp)
        database, log = directory / "probe.sqlite", directory / "requests.jsonl"
        initialize(database)
        server = LabServer(database, log)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()

        def read_catalog(_index):
            started = time.perf_counter()
            try:
                response = requests.get(server.url + "/api/products", timeout=3)
                rows = response.json().get("products", [])
                ok = response.status_code == 200 and {
                    p["sku"]: p["stock"] for p in rows
                } == {
                    "CABLE": 1,
                    "HEADPHONES": 8,
                }
            except (
                requests.RequestException,
                ValueError,
                KeyError,
                TypeError,
                AttributeError,
            ):
                ok = False
            return (time.perf_counter() - started) * 1000, ok

        started = time.perf_counter()
        try:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                results = list(pool.map(read_catalog, range(request_count)))
            elapsed = time.perf_counter() - started
        finally:
            server.shutdown()
            server.server_close()
            thread.join(3)
        success = [latency for latency, ok in results if ok]
        failures = request_count - len(success)
        return {
            "scope": "disposable local fixture, GET /api/products",
            "requests": request_count,
            "workers": workers,
            "failures": failures,
            "error_rate": failures / request_count,
            "elapsed_seconds": round(elapsed, 3),
            "requests_per_second": round(request_count / elapsed, 2),
            "latency_method": "nearest rank, successful requests only",
            "p50_ms": round(percentile(success, 0.5), 2) if success else None,
            "p95_ms": round(percentile(success, 0.95), 2) if success else None,
            "p99_ms": round(percentile(success, 0.99), 2) if success else None,
            "max_ms": round(max(success), 2) if success else None,
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requests", type=int, default=100)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument(
        "--output", type=Path, default=Path("test-results/performance.json")
    )
    args = parser.parse_args()
    try:
        result = run_probe(args.requests, args.workers)
    except ValueError as exc:
        parser.error(str(exc))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(result, indent=2) + "\n"
    args.output.write_text(content, encoding="utf-8")
    print(content, end="")
    return int(result["failures"] > 0)


if __name__ == "__main__":
    raise SystemExit(main())
