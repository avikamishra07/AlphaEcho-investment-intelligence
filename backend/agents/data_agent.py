"""
AlphaEcho – Data Agent
Fetches real stock data via yfinance; falls back to mock data if unavailable.
"""

from __future__ import annotations

import sys
import os
import math
from datetime import date, timedelta

# Add project root to path so sibling packages resolve correctly
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from data.mock_data import (
    generate_price_series,
    get_current_price as mock_price,
    get_30d_return   as mock_30d_return,
    available_symbols,
    MOCK_30D_RETURNS,
)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _try_import_yfinance():
    try:
        import yfinance as yf          # type: ignore
        return yf
    except Exception:
        return None


def _yf_fetch(symbol: str, days: int = 30):
    """
    Try to pull *days* days of history from Yahoo Finance.
    Returns list[dict] on success, None on any failure.
    """
    yf = _try_import_yfinance()
    if yf is None:
        return None

    try:
        end   = date.today()
        start = end - timedelta(days=days + 5)   # extra buffer for weekends
        ticker = yf.Ticker(symbol)
        hist   = ticker.history(start=start.isoformat(), end=end.isoformat())

        if hist is None or len(hist) == 0:
            return None

        result = []
        for ts, row in hist.iterrows():
            result.append({
                "date":   ts.date().isoformat(),
                "open":   round(float(row["Open"]),  2),
                "high":   round(float(row["High"]),  2),
                "low":    round(float(row["Low"]),   2),
                "close":  round(float(row["Close"]), 2),
                "volume": int(row.get("Volume", 0)),
            })

        return result[-days:] if len(result) >= days else result
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def fetch_price_series(symbol: str, days: int = 30) -> dict:
    """
    Return price series + metadata for *symbol*.

    Response schema
    ---------------
    {
      "symbol":   str,
      "source":   "live" | "mock",
      "days":     int,
      "series":   list[{date, open, high, low, close, volume}],
      "price_start": float,
      "price_end":   float,
      "return_pct":  float,
    }
    """
    symbol = symbol.upper().strip()

    series = _yf_fetch(symbol, days)
    source = "live"

    if series is None or len(series) < 2:
        series = generate_price_series(symbol, days)
        source = "mock"

    price_start = series[0]["close"]
    price_end   = series[-1]["close"]
    ret_pct     = ((price_end - price_start) / price_start) * 100.0

    return {
        "symbol":      symbol,
        "source":      source,
        "days":        len(series),
        "series":      series,
        "price_start": round(price_start, 2),
        "price_end":   round(price_end,   2),
        "return_pct":  round(ret_pct,     2),
    }


def fetch_current_price(symbol: str) -> float:
    """Return the most recent closing price for *symbol*."""
    symbol = symbol.upper().strip()
    data = fetch_price_series(symbol, days=5)
    return data["price_end"]


def fetch_return_pct(symbol: str, days: int = 30) -> float:
    """Return the *days*-day percentage return for *symbol*."""
    data = fetch_price_series(symbol, days)
    return data["return_pct"]


def fetch_market_universe(top_n: int = 20) -> list[dict]:
    """
    Return return data for the full mock universe (or live if available).
    Used by the Opportunity Agent.
    """
    symbols = available_symbols()
    universe = []

    for sym in symbols:
        try:
            ret = fetch_return_pct(sym)
        except Exception:
            ret = MOCK_30D_RETURNS.get(sym, 0.0)

        universe.append({"symbol": sym, "return_pct": round(ret, 2)})

    # Sort descending by return
    universe.sort(key=lambda x: x["return_pct"], reverse=True)
    return universe[:top_n]
