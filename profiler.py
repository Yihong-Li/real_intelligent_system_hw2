from __future__ import annotations

import cProfile
import io
import pstats
import timeit
import tracemalloc
from dataclasses import dataclass
from typing import Callable, Dict, List, Tuple

from models import MarketDataPoint, Strategy


@dataclass(frozen=True)
class BenchmarkResult:
    name: str
    n_ticks: int
    runtime_seconds: float
    peak_memory_mb: float
    cprofile_top: str  # text snippet


def _run_strategy(strategy: Strategy, ticks: List[MarketDataPoint]) -> int:
    """
    Execute strategy over all ticks.

    Time: depends on strategy. This is the inner loop for benchmarking.
    Space: only strategy state + ephemeral signal list.
    """
    strategy.reset()
    signal_count = 0
    for t in ticks:
        sigs = strategy.generate_signals(t)
        signal_count += len(sigs)
    return signal_count


def measure_time_timeit(strategy: Strategy, ticks: List[MarketDataPoint], repeats: int = 3) -> float:
    """
    Measure runtime using timeit. Returns best runtime across repeats.
    """
    def fn() -> None:
        _run_strategy(strategy, ticks)

    times = timeit.repeat(fn, number=1, repeat=repeats)
    return min(times)


def measure_peak_memory_mb(strategy: Strategy, ticks: List[MarketDataPoint]) -> float:
    """
    Measure peak memory usage.
    Returns MB.
    """
    try:
        from memory_profiler import memory_usage  # type: ignore

        def fn() -> None:
            _run_strategy(strategy, ticks)

        # max_usage=True -> returns a float (MiB) in most versions
        peak_mib = memory_usage((fn, (), {}), max_usage=True)
        return float(peak_mib)  # already MiB-ish
    except Exception:
        tracemalloc.start()
        _run_strategy(strategy, ticks)
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        return peak / (1024 * 1024)


def measure_cprofile(strategy: Strategy, ticks: List[MarketDataPoint], top_n: int = 15) -> str:
    """
    Run cProfile and return top hotspots as text.
    """
    pr = cProfile.Profile()
    pr.enable()
    _run_strategy(strategy, ticks)
    pr.disable()

    s = io.StringIO()
    ps = pstats.Stats(pr, stream=s).strip_dirs().sort_stats("cumtime")
    ps.print_stats(top_n)
    return s.getvalue()


def benchmark_strategy(
    name: str,
    strategy: Strategy,
    ticks: List[MarketDataPoint],
    repeats: int = 3,
) -> BenchmarkResult:
    rt = measure_time_timeit(strategy, ticks, repeats=repeats)
    mem = measure_peak_memory_mb(strategy, ticks)
    prof = measure_cprofile(strategy, ticks, top_n=15)
    return BenchmarkResult(name=name, n_ticks=len(ticks), runtime_seconds=rt, peak_memory_mb=mem, cprofile_top=prof)


def run_benchmarks(
    strategies: List[Tuple[str, Strategy]],
    ticks_by_size: Dict[int, List[MarketDataPoint]],
    repeats: int = 3,
) -> List[BenchmarkResult]:
    results: List[BenchmarkResult] = []
    for n, ticks in ticks_by_size.items():
        for name, strat in strategies:
            results.append(benchmark_strategy(name, strat, ticks, repeats=repeats))
    return results
