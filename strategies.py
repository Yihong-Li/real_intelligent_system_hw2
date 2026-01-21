from __future__ import annotations

from collections import defaultdict, deque
from typing import Deque, Dict, List

from models import MarketDataPoint, Signal, Strategy


class NaiveMovingAverageStrategy(Strategy):
    """
    Naive moving average strategy (full history; recompute from scratch).

    For each tick:
      - Append price to history list for that symbol.
      - Recompute average by summing the entire list.

    Time per tick: O(m) where m = number of seen ticks for that symbol so far.
    Over N ticks: O(N^2) in the worst case (if mostly one symbol).

    Space: O(N) to store full price history (lists per symbol).

    This intentionally demonstrates poor scaling.
    """

    def __init__(self) -> None:
        self._history: Dict[str, List[float]] = defaultdict(list)

    def reset(self) -> None:
        self._history.clear()

    def generate_signals(self, tick: MarketDataPoint) -> List[Signal]:
        prices = self._history[tick.symbol]
        prices.append(tick.price)  # amortized O(1)

        # O(m) sum over full history for this symbol
        avg = sum(prices) / len(prices)

        action = "BUY" if tick.price > avg else "SELL" if tick.price < avg else "HOLD"
        return [Signal(tick.timestamp, tick.symbol, action, tick.price, avg)]


class WindowedMovingAverageStrategy(Strategy):
    """
    Windowed moving average (fixed-size sliding window with incremental updates).

    Maintain:
      - deque of last k prices per symbol
      - running sum per symbol

    Time per tick: O(1)
      - push/pop deque: O(1)
      - update sum: O(1)
      - compute avg: O(1)

    Space: O(k * S) where S = number of symbols (bounded by window).
    """

    def __init__(self, window_size: int = 10) -> None:
        if window_size <= 0:
            raise ValueError("window_size must be positive")
        self.k = window_size
        self._buf: Dict[str, Deque[float]] = defaultdict(deque)
        self._sum: Dict[str, float] = defaultdict(float)

    def reset(self) -> None:
        self._buf.clear()
        self._sum.clear()

    def generate_signals(self, tick: MarketDataPoint) -> List[Signal]:
        buf = self._buf[tick.symbol]
        s = self._sum[tick.symbol]

        buf.append(tick.price)         # O(1)
        s += tick.price                # O(1)

        if len(buf) > self.k:
            removed = buf.popleft()    # O(1)
            s -= removed               # O(1)

        self._sum[tick.symbol] = s
        avg = s / len(buf)             # O(1)

        action = "BUY" if tick.price > avg else "SELL" if tick.price < avg else "HOLD"
        return [Signal(tick.timestamp, tick.symbol, action, tick.price, avg)]


class OptimizedCumulativeAverageStrategy(Strategy):
    """
    Optimization challenge: refactor naive strategy to reduce runtime and memory.
    For cumulative average, we do NOT need full history:
      - Keep count and running sum per symbol.

    Time per tick: O(1)
    Space: O(S) where S = number of symbols (no full history)

    Note: This computes a *cumulative* average, not a fixed-window average.
    """

    def __init__(self) -> None:
        self._count: Dict[str, int] = defaultdict(int)
        self._sum: Dict[str, float] = defaultdict(float)

    def reset(self) -> None:
        self._count.clear()
        self._sum.clear()

    def generate_signals(self, tick: MarketDataPoint) -> List[Signal]:
        self._count[tick.symbol] += 1          # O(1)
        self._sum[tick.symbol] += tick.price   # O(1)

        avg = self._sum[tick.symbol] / self._count[tick.symbol]  # O(1)
        action = "BUY" if tick.price > avg else "SELL" if tick.price < avg else "HOLD"
        return [Signal(tick.timestamp, tick.symbol, action, tick.price, avg)]
