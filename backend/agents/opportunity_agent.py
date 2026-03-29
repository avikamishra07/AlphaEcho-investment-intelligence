"""
AlphaEcho – Opportunity Agent
Identifies top-performing stocks in the universe that the user did NOT hold.
"""

from __future__ import annotations

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from backend.agents.data_agent import fetch_market_universe


def find_opportunities(
    held_symbols: list[str],
    top_n: int = 5,
) -> dict:
    """
    Return the best-performing stocks the user missed.

    Parameters
    ----------
    held_symbols : symbols already in the user's portfolio (excluded from results)
    top_n        : how many opportunities to surface

    Returns
    -------
    {
      "top_missed": [{"symbol", "return_pct", "rank"}, ...],
      "market_universe": [full sorted list],
      "user_avg_return": float,   # average return of held symbols in universe
      "market_avg_return": float, # simple average of universe
    }
    """
    held_upper   = {s.upper() for s in held_symbols}
    universe     = fetch_market_universe(top_n=50)           # full universe sorted desc

    missed       = [u for u in universe if u["symbol"] not in held_upper]
    top_missed   = missed[:top_n]

    for i, item in enumerate(top_missed, start=1):
        item["rank"] = i

    # Stats
    held_in_universe = [u for u in universe if u["symbol"] in held_upper]
    user_avg   = (
        sum(h["return_pct"] for h in held_in_universe) / len(held_in_universe)
        if held_in_universe else 0.0
    )
    market_avg = (
        sum(u["return_pct"] for u in universe) / len(universe)
        if universe else 0.0
    )

    return {
        "top_missed":        top_missed,
        "market_universe":   universe,
        "user_avg_return":   round(user_avg,   2),
        "market_avg_return": round(market_avg, 2),
        "alpha_vs_market":   round(user_avg - market_avg, 2),
    }
