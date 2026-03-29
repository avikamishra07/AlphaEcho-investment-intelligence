"""
AlphaEcho – Timing Agent
Analyses entry price vs current price and suggests optimal timing observations.
Pure Python, no heavy math libraries.
"""

from __future__ import annotations

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from backend.agents.data_agent import fetch_price_series


def _find_min_price_in_series(series: list[dict]) -> tuple[str, float]:
    """Return (date_str, min_close) from a price series."""
    min_entry = min(series, key=lambda d: d["close"])
    return min_entry["date"], min_entry["close"]


def _find_max_price_in_series(series: list[dict]) -> tuple[str, float]:
    """Return (date_str, max_close) from a price series."""
    max_entry = max(series, key=lambda d: d["close"])
    return max_entry["date"], max_entry["close"]


def analyze_timing(portfolio_result: dict) -> list[dict]:
    """
    For each holding, assess whether the user entered at a suboptimal price
    versus the 30-day low and quantify the opportunity cost of late entry.

    Returns
    -------
    list of dicts:
      {
        "symbol":           str,
        "buy_price":        float,
        "optimal_price":    float,  # 30-day low (best possible entry in window)
        "current_price":    float,
        "late_entry_cost":  float,  # how much extra paid vs optimal entry per share
        "late_entry_pct":   float,  # that cost as % of optimal price
        "extra_gain_missed":float,  # per-share extra gain if bought at optimal
        "total_gain_if_optimal": float,  # total gain for all shares if entered at low
        "message":          str,
        "flag":             str,
      }
    """
    results = []

    for h in portfolio_result["holdings"]:
        symbol      = h["symbol"]
        shares      = h["shares"]
        buy_price   = h["buy_price"]
        curr_price  = h["current_price"]

        # Fetch 30-day series
        data   = fetch_price_series(symbol, days=30)
        series = data["series"]

        min_date, min_price = _find_min_price_in_series(series)
        max_date, max_price = _find_max_price_in_series(series)

        late_entry_cost  = buy_price - min_price
        late_entry_pct   = (late_entry_cost / min_price * 100.0) if min_price else 0.0

        # Extra gain per share you would have made by buying at the 30-day low
        actual_gain_per_share  = curr_price - buy_price
        optimal_gain_per_share = curr_price - min_price
        extra_gain_per_share   = optimal_gain_per_share - actual_gain_per_share

        total_extra = extra_gain_per_share * shares

        # Categorise
        if late_entry_pct > 10:
            flag = "late_entry_high"
            msg  = (
                f"You bought {symbol} at ${buy_price:.2f}, but the 30-day low was "
                f"${min_price:.2f} on {min_date}. "
                f"Entering earlier could have added ${total_extra:,.2f} in gains "
                f"across your {shares} shares ({late_entry_pct:.1f} % cheaper entry)."
            )
        elif late_entry_pct > 3:
            flag = "late_entry_moderate"
            msg  = (
                f"{symbol} had a 30-day low of ${min_price:.2f} on {min_date}. "
                f"Your entry at ${buy_price:.2f} was {late_entry_pct:.1f} % higher — "
                f"about ${abs(total_extra):,.2f} in missed upside across {shares} shares."
            )
        elif late_entry_pct < -3:
            flag = "early_entry_good"
            msg  = (
                f"Nice timing on {symbol}! You entered below the 30-day average, "
                f"capturing an extra ${abs(total_extra):,.2f} in value versus a later entry."
            )
        else:
            flag = "timing_ok"
            msg  = (
                f"{symbol} entry timing looks reasonable — within 3 % of the 30-day low."
            )

        results.append({
            "symbol":               symbol,
            "buy_price":            round(buy_price,        2),
            "optimal_price":        round(min_price,        2),
            "optimal_price_date":   min_date,
            "current_price":        round(curr_price,       2),
            "late_entry_cost":      round(late_entry_cost,  2),
            "late_entry_pct":       round(late_entry_pct,   2),
            "extra_gain_missed":    round(total_extra,      2),
            "message":              msg,
            "flag":                 flag,
        })

    return results
