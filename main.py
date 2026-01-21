from __future__ import annotations

import argparse
from typing import Dict, List, Tuple

from data_loader import ensure_market_data_csv, parse_market_data_csv
from models import MarketDataPoint
from profiler import run_benchmarks
from reporting import write_complexity_report
from strategies import (
    NaiveMovingAverageStrategy,
    WindowedMovingAverageStrategy,
    OptimizedCumulativeAverageStrategy,
)


def slice_ticks(points: List[MarketDataPoint], sizes: List[int]) -> Dict[int, List[MarketDataPoint]]:
    out: Dict[int, List[MarketDataPoint]] = {}
    for n in sizes:
        out[n] = points[:n]
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", default="market_data.csv", help="Path to market_data.csv")
    parser.add_argument("--generate_n", type=int, default=100_000, help="Rows to generate if csv missing")
    parser.add_argument("--window", type=int, default=10, help="Window size for windowed moving average")
    parser.add_argument("--repeats", type=int, default=3, help="timeit repeats")
    parser.add_argument("--sizes", nargs="+", type=int, default=[1_000, 10_000, 100_000], help="Benchmark sizes")
    args = parser.parse_args()

    ensure_market_data_csv(args.csv, n_rows=args.generate_n)
    points = parse_market_data_csv(args.csv)

    ticks_by_size = slice_ticks(points, args.sizes)

    strategies: List[Tuple[str, object]] = [
        ("NaiveMovingAverageStrategy", NaiveMovingAverageStrategy()),
        (f"WindowedMovingAverageStrategy(k={args.window})", WindowedMovingAverageStrategy(window_size=args.window)),
        ("OptimizedCumulativeAverageStrategy", OptimizedCumulativeAverageStrategy()),
    ]

    results = run_benchmarks(strategies=strategies, ticks_by_size=ticks_by_size, repeats=args.repeats)

    write_complexity_report(results, out_path="complexity_report.md", artifacts_dir="artifacts")
    print("Done. Generated complexity_report.md and artifacts/ plots.")


if __name__ == "__main__":
    main()
