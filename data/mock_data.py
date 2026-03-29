"""
AlphaEcho – Mock Stock Data
Pure Python fallback data used when yfinance is unavailable or fails.
All prices are plausible illustrative values (not real financial advice).
"""

import random
import math
from datetime import date, timedelta

# ---------------------------------------------------------------------------
# 30-day price series for commonly traded symbols
# Each series starts from a base price and uses a simple random-walk model.
# ---------------------------------------------------------------------------

MOCK_BASE_PRICES: dict[str, float] = {
    # Mega-cap tech
    "AAPL": 178.0,
    "MSFT": 415.0,
    "GOOGL": 175.0,
    "AMZN": 195.0,
    "NVDA": 870.0,
    "META": 505.0,
    "TSLA": 175.0,
    # Finance
    "JPM": 198.0,
    "BAC": 38.0,
    "V": 278.0,
    # Healthcare
    "JNJ": 148.0,
    "UNH": 490.0,
    # Energy
    "XOM": 115.0,
    "CVX": 158.0,
    # ETFs
    "SPY": 525.0,
    "QQQ": 450.0,
    "VOO": 483.0,
    # Consumer
    "WMT": 68.0,
    "COST": 790.0,
    "NKE": 94.0,
}

# Pre-seeded 30-day returns so results are deterministic for demo mode
MOCK_30D_RETURNS: dict[str, float] = {
    "AAPL":  5.2,
    "MSFT":  8.7,
    "GOOGL": 11.3,
    "AMZN":  14.6,
    "NVDA":  28.4,
    "META":  18.9,
    "TSLA": -6.3,
    "JPM":   4.1,
    "BAC":   2.8,
    "V":     3.6,
    "JNJ":  -1.2,
    "UNH":   0.9,
    "XOM":   2.1,
    "CVX":   1.7,
    "SPY":   4.8,
    "QQQ":   9.2,
    "VOO":   4.5,
    "WMT":   6.3,
    "COST":  12.1,
    "NKE":  -3.4,
}


def generate_price_series(symbol: str, days: int = 30) -> list[dict]:
    """
    Generate a synthetic daily OHLCV series for *symbol* going back *days* days.
    Uses a geometric Brownian motion approximation seeded by symbol name so
    results are consistent across calls.
    """
    base = MOCK_BASE_PRICES.get(symbol, 100.0)
    target_return = MOCK_30D_RETURNS.get(symbol, 0.0) / 100.0

    # Seed RNG from symbol so prices are reproducible
    rng = random.Random(hash(symbol) % (2**32))

    daily_drift = target_return / days
    daily_vol = 0.012  # ~1.2 % daily volatility

    prices = []
    today = date.today()
    price = base / (1 + target_return)  # start from implied 30d-ago price

    for i in range(days):
        day = today - timedelta(days=days - i)
        shock = rng.gauss(0, 1)
        price *= math.exp(daily_drift + daily_vol * shock)
        open_p  = round(price * rng.uniform(0.998, 1.002), 2)
        high_p  = round(price * rng.uniform(1.002, 1.015), 2)
        low_p   = round(price * rng.uniform(0.985, 0.998), 2)
        close_p = round(price, 2)
        volume  = int(rng.uniform(5_000_000, 50_000_000))

        prices.append({
            "date":   day.isoformat(),
            "open":   open_p,
            "high":   high_p,
            "low":    low_p,
            "close":  close_p,
            "volume": volume,
        })

    return prices


def get_current_price(symbol: str) -> float:
    """Return the latest mock closing price for *symbol*."""
    series = generate_price_series(symbol, days=30)
    return series[-1]["close"]


def get_30d_return(symbol: str) -> float:
    """Return the 30-day percentage return for *symbol* (mock)."""
    return MOCK_30D_RETURNS.get(symbol, 0.0)


def available_symbols() -> list[str]:
    return list(MOCK_BASE_PRICES.keys())


# ---------------------------------------------------------------------------
# Sample portfolio used in demo / README examples
# ---------------------------------------------------------------------------

SAMPLE_PORTFOLIO = [
    {"symbol": "AAPL",  "shares": 10,  "buy_price": 169.0},
    {"symbol": "TSLA",  "shares":  5,  "buy_price": 187.0},
    {"symbol": "JPM",   "shares": 15,  "buy_price": 190.0},
]
