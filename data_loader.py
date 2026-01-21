from __future__ import annotations

import csv
import os
import random
from datetime import datetime, timedelta
from typing import List

from models import MarketDataPoint


CSV_HEADERS = ["timestamp", "symbol", "price"]


def parse_market_data_csv(path: str) -> List[MarketDataPoint]:
    """
    Read market_data.csv using the built-in csv module.

    Time: O(N) to read N rows.
    Space:
      - O(N) for the list of MarketDataPoint objects (stores full dataset).
      - This is the "full dataset in memory" approach.
    """
    points: List[MarketDataPoint] = []
    with open(path, "r", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            ts = datetime.fromisoformat(row["timestamp"])
            sym = row["symbol"]
            price = float(row["price"])
            points.append(MarketDataPoint(timestamp=ts, symbol=sym, price=price))
    return points


def write_synthetic_market_data_csv(
    path: str,
    n_rows: int,
    symbols: List[str] | None = None,
    start_time: datetime | None = None,
    dt_seconds: int = 1,
    seed: int = 42,
) -> None:
    """
    Generate synthetic market data
    
    Time: O(N)
    Space: O(1) extra if streamed row-by-row to disk (we do that).
    """
    if symbols is None:
        symbols = ["AAPL", "MSFT", "GOOG", "AMZN", "TSLA"]
    if start_time is None:
        start_time = datetime(2024, 1, 1, 9, 30, 0)

    rng = random.Random(seed)

    # Initialize per-symbol starting prices
    last_price = {s: rng.uniform(80.0, 300.0) for s in symbols}

    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(CSV_HEADERS)

        ts = start_time
        for i in range(n_rows):
            sym = symbols[i % len(symbols)]

            # Random walk: price_{t+1} = price_t + drift + noise
            drift = 0.0002 * last_price[sym]
            noise = rng.gauss(0.0, 0.01 * last_price[sym])  # ~1% std
            new_price = max(0.01, last_price[sym] + drift + noise)
            last_price[sym] = new_price

            writer.writerow([ts.isoformat(), sym, f"{new_price:.6f}"])
            ts += timedelta(seconds=dt_seconds)


def ensure_market_data_csv(path: str, n_rows: int = 100_000) -> None:
    """
    If market_data.csv doesn't exist, generate it.
    """
    if not os.path.exists(path):
        write_synthetic_market_data_csv(path=path, n_rows=n_rows)
