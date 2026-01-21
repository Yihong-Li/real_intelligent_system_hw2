from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from abc import ABC, abstractmethod
from typing import List, Optional


@dataclass(frozen=True)
class MarketDataPoint:
    """
    Immutable market tick.

    Space:
      - Each MarketDataPoint is O(1) space.
      - Storing N ticks in a list is O(N).
    """
    timestamp: datetime
    symbol: str
    price: float


@dataclass(frozen=True)
class Signal:
    """
    A simple trading signal generated per tick.
    """
    timestamp: datetime
    symbol: str
    action: str  # "BUY" or "SELL" or "HOLD"
    price: float
    reference: float  # moving average used for decision


class Strategy(ABC):
    """
    Strategy interface. Streaming-friendly: consume one tick, output signals.
    """

    @abstractmethod
    def generate_signals(self, tick: MarketDataPoint) -> List[Signal]:
        raise NotImplementedError

    def reset(self) -> None:
        """Reset internal state so the strategy can be reused in benchmarks."""
        return
