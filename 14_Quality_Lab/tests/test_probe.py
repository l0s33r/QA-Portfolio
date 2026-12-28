import pytest

from performance_probe import percentile, run_probe


@pytest.mark.diagnostic
def test_nearest_rank_and_bounded_local_probe():
    assert percentile([40, 10, 20, 30], 0.5) == 20
    assert percentile([40, 10, 20, 30], 0.95) == 40
    result = run_probe(12, 3)
    assert result["requests"] == 12
    assert result["failures"] == 0
    assert result["error_rate"] == 0
    assert result["requests_per_second"] > 0
    assert (
        0
        <= result["p50_ms"]
        <= result["p95_ms"]
        <= result["p99_ms"]
        <= result["max_ms"]
    )


@pytest.mark.diagnostic
@pytest.mark.parametrize("requests,workers", [(0, 1), (32, 33), (2, 3), (1001, 1)])
def test_probe_limits(requests, workers):
    with pytest.raises(ValueError, match="Use 1"):
        run_probe(requests, workers)
