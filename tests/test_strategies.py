from __future__ import annotations

from datetime import datetime, timedelta

from models import MarketDataPoint
from strategies import NaiveMovingAverageStrategy, WindowedMovingAverageStrategy, OptimizedCumulativeAverageStrategy


def _ticks(prices, symbol="AAPL"):
    t0 = datetime(2024, 1, 1, 9, 30, 0)
    out = []
    for i, p in enumerate(prices):
        out.append(MarketDataPoint(timestamp=t0 + timedelta(seconds=i), symbol=symbol, price=float(p)))
    return out


def test_naive_generates_signals():
    strat = NaiveMovingAverageStrategy()
    ticks = _ticks([10, 20, 30])
    sigs = []
    for t in ticks:
        sigs.extend(strat.generate_signals(t))
    assert len(sigs) == 3
    assert sigs[0].reference == 10.0
    assert sigs[1].reference == 15.0
    assert sigs[2].reference == 20.0


def test_windowed_average_correct_small():
    strat = WindowedMovingAverageStrategy(window_size=2)
    ticks = _ticks([10, 20, 30])
    refs = [strat.generate_signals(t)[0].reference for t in ticks]
    assert refs[0] == 10.0          # [10]
    assert refs[1] == 15.0          # [10,20]
    assert refs[2] == 25.0          # [20,30]


def test_optimized_cumulative_matches_naive_references():
    naive = NaiveMovingAverageStrategy()
    opt = OptimizedCumulativeAverageStrategy()
    ticks = _ticks([5, 15, 25, 35])
    for t in ticks:
        r1 = naive.generate_signals(t)[0].reference
        r2 = opt.generate_signals(t)[0].reference
        assert abs(r1 - r2) < 1e-12
