from __future__ import annotations

import time
from datetime import datetime, timedelta

from models import MarketDataPoint
from strategies import OptimizedCumulativeAverageStrategy


def test_optimized_under_1s_for_100k_ticks():
    # This is a coarse test; environment-dependent, but usually passes easily.
    n = 100_000
    t0 = datetime(2024, 1, 1, 9, 30, 0)
    ticks = [
        MarketDataPoint(timestamp=t0 + timedelta(seconds=i), symbol="AAPL", price=100.0 + (i % 10))
        for i in range(n)
    ]

    strat = OptimizedCumulativeAverageStrategy()
    start = time.perf_counter()
    for t in ticks:
        strat.generate_signals(t)
    elapsed = time.perf_counter() - start

    assert elapsed < 1.0
