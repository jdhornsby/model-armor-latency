import time

import pytest

from model_armor_study.timing import compute_stats, time_call


class TestComputeStats:
    def test_single_value(self) -> None:
        stats = compute_stats([42.0])
        assert stats.n == 1
        assert stats.mean == 42.0
        assert stats.min == 42.0
        assert stats.max == 42.0
        assert stats.p50 == 42.0
        assert stats.p99 == 42.0

    def test_uniform_distribution(self) -> None:
        durations = list(range(1, 101))  # 1 to 100
        stats = compute_stats([float(d) for d in durations])
        assert stats.n == 100
        assert stats.min == 1.0
        assert stats.max == 100.0
        assert stats.mean == 50.5
        assert stats.p50 == 50.0
        assert stats.p90 == 90.0
        assert stats.p95 == 95.0
        assert stats.p99 == 99.0

    def test_empty_raises(self) -> None:
        with pytest.raises(ValueError, match="empty"):
            compute_stats([])

    def test_all_same_value(self) -> None:
        stats = compute_stats([7.0] * 50)
        assert stats.p50 == 7.0
        assert stats.p99 == 7.0
        assert stats.mean == 7.0

    def test_two_values(self) -> None:
        stats = compute_stats([10.0, 20.0])
        assert stats.n == 2
        assert stats.min == 10.0
        assert stats.max == 20.0
        assert stats.p50 == 10.0


class TestTimeCall:
    def test_returns_result_and_positive_duration(self) -> None:
        result = time_call(lambda: "hello")
        assert result.value == "hello"
        assert result.duration_ms >= 0

    def test_measures_sleep(self) -> None:
        result = time_call(lambda: time.sleep(0.05))
        assert result.duration_ms >= 45  # allow small tolerance

    def test_propagates_exceptions(self) -> None:
        with pytest.raises(RuntimeError, match="boom"):
            time_call(lambda: (_ for _ in ()).throw(RuntimeError("boom")))
