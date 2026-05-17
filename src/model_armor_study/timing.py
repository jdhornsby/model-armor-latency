"""Latency measurement and percentile statistics."""

import statistics
import time
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class TimedResult[T]:
    value: T
    duration_ms: float


@dataclass(frozen=True)
class LatencyStats:
    n: int
    mean: float
    min: float
    max: float
    p50: float
    p90: float
    p95: float
    p99: float


def time_call[T](fn: Callable[[], T]) -> TimedResult[T]:
    start = time.perf_counter()
    result = fn()
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return TimedResult(value=result, duration_ms=elapsed_ms)


def compute_stats(durations: list[float]) -> LatencyStats:
    if not durations:
        raise ValueError("Cannot compute stats on empty duration list")

    sorted_d = sorted(durations)
    n = len(sorted_d)

    return LatencyStats(
        n=n,
        mean=statistics.mean(sorted_d),
        min=sorted_d[0],
        max=sorted_d[-1],
        p50=_percentile(sorted_d, 0.50),
        p90=_percentile(sorted_d, 0.90),
        p95=_percentile(sorted_d, 0.95),
        p99=_percentile(sorted_d, 0.99),
    )


def _percentile(sorted_values: list[float], q: float) -> float:
    n = len(sorted_values)
    idx = int(q * (n - 1))
    return sorted_values[idx]
