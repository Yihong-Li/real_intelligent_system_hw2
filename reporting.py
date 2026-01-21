from __future__ import annotations

import os
from dataclasses import asdict
from typing import Dict, List, Tuple

import matplotlib.pyplot as plt

from profiler import BenchmarkResult


def _ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def results_to_tables(results: List[BenchmarkResult]) -> Tuple[str, str]:
    """
    Produce markdown tables for runtime and memory.
    """
    # Group by strategy then size for nicer layout
    rows = [asdict(r) for r in results]
    rows.sort(key=lambda x: (x["name"], x["n_ticks"]))

    runtime_lines = [
        "| Strategy | N ticks | Runtime (s) |",
        "|---|---:|---:|",
    ]
    memory_lines = [
        "| Strategy | N ticks | Peak Memory (MB) |",
        "|---|---:|---:|",
    ]

    for r in rows:
        runtime_lines.append(f'| {r["name"]} | {r["n_ticks"]} | {r["runtime_seconds"]:.6f} |')
        memory_lines.append(f'| {r["name"]} | {r["n_ticks"]} | {r["peak_memory_mb"]:.3f} |')

    return "\n".join(runtime_lines), "\n".join(memory_lines)


def plot_scaling(results: List[BenchmarkResult], out_dir: str = "artifacts") -> Tuple[str, str]:
    """
    Save:
      - runtime_vs_n.png
      - memory_vs_n.png
    """
    _ensure_dir(out_dir)

    # Strategy -> (N list, runtime list, memory list)
    by_name: Dict[str, List[BenchmarkResult]] = {}
    for r in results:
        by_name.setdefault(r.name, []).append(r)

    for name in by_name:
        by_name[name].sort(key=lambda x: x.n_ticks)

    # Runtime plot
    plt.figure()
    for name, rs in by_name.items():
        xs = [r.n_ticks for r in rs]
        ys = [r.runtime_seconds for r in rs]
        plt.plot(xs, ys, marker="o", label=name)
    plt.xlabel("Input size (N ticks)")
    plt.ylabel("Runtime (seconds)")
    plt.title("Runtime vs Input Size")
    plt.legend()
    runtime_path = os.path.join(out_dir, "runtime_vs_n.png")
    plt.savefig(runtime_path, dpi=150, bbox_inches="tight")
    plt.close()

    # Memory plot
    plt.figure()
    for name, rs in by_name.items():
        xs = [r.n_ticks for r in rs]
        ys = [r.peak_memory_mb for r in rs]
        plt.plot(xs, ys, marker="o", label=name)
    plt.xlabel("Input size (N ticks)")
    plt.ylabel("Peak Memory (MB)")
    plt.title("Memory vs Input Size")
    plt.legend()
    memory_path = os.path.join(out_dir, "memory_vs_n.png")
    plt.savefig(memory_path, dpi=150, bbox_inches="tight")
    plt.close()

    return runtime_path, memory_path


def write_complexity_report(
    results: List[BenchmarkResult],
    out_path: str = "complexity_report.md",
    artifacts_dir: str = "artifacts",
) -> None:
    runtime_table, memory_table = results_to_tables(results)
    runtime_plot, memory_plot = plot_scaling(results, out_dir=artifacts_dir)

    # Complexity annotations (theoretical Big-O) to include in the report.
    complexity_notes = """
## Theoretical Complexity (Big-O)

### Data ingestion + storage
- Parsing CSV into a list of `MarketDataPoint`:
  - Time: O(N)
  - Space: O(N) (stores all ticks in memory)

### NaiveMovingAverageStrategy
- Per tick (for a given symbol with m historical prices):
  - Time: O(m) due to `sum(prices)` over full history
  - Space: O(m) history storage
- Worst case over N ticks: Time O(N^2), Space O(N)

### WindowedMovingAverageStrategy (window size k)
- Per tick:
  - Time: O(1) (deque push/pop + sum update)
  - Space: O(k) per symbol (bounded buffer)
- Over N ticks: Time O(N), Space O(k * S)

### OptimizedCumulativeAverageStrategy
- Per tick:
  - Time: O(1) (update count + sum)
  - Space: O(1) per symbol
- Over N ticks: Time O(N), Space O(S)
"""

    # Include one cProfile snippet per strategy/size (trimmed in markdown)
    # Keep report readable: show the first result per (name, n_ticks) already top-15 lines
    results_sorted = sorted(results, key=lambda r: (r.name, r.n_ticks))
    prof_sections = []
    for r in results_sorted:
        prof_sections.append(
            f"### cProfile Hotspots — {r.name} @ N={r.n_ticks}\n\n"
            f"```text\n{r.cprofile_top.strip()}\n```\n"
        )
    prof_text = "\n".join(prof_sections)

    md = f"""# Runtime & Space Complexity in Financial Signal Processing

This report compares multiple moving-average trading strategies using **theoretical Big-O analysis** and **empirical profiling** (runtime + memory) across input sizes.

## Benchmark Results (Runtime)

{runtime_table}

## Benchmark Results (Memory)

{memory_table}

## Scaling Plots

- Runtime vs N: `{runtime_plot}`
- Memory vs N: `{memory_plot}`

![Runtime vs N]({runtime_plot})
![Memory vs N]({memory_plot})

{complexity_notes}

## Narrative Summary

- The **naive** strategy scales poorly because it recomputes the moving average by summing the full history each tick, leading to quadratic behavior in the worst case.
- The **windowed** strategy bounds memory to the most recent window and maintains a running sum, giving linear time overall and stable memory.
- The **optimized cumulative** strategy removes full-history storage entirely (per-symbol running sum + count), making it both fast and memory-efficient, but it computes a cumulative average rather than a fixed-window average.

{prof_text}
"""
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(md)
