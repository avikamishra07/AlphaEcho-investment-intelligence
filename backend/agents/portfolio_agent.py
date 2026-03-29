"""
AlphaEcho – Portfolio Agent
Computes current portfolio value, cost basis, returns, and per-holding breakdown.
Pure Python – no pandas, no numpy.
"""

from __future__ import annotations

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from backend.agents.data_agent import fetch_current_price, fetch_return_pct


# ---------------------------------------------------------------------------
# Types / schemas (plain dicts – no dataclasses needed)
# ---------------------------------------------------------------------------
#
# Input holding:
#   { "symbol": str, "shares": float, "buy_price": float }
#
# Output holding:
#   { ...input, "current_price", "cost_basis", "current_value",
#               "gain_loss", "gain_loss_pct", "return_30d_pct" }
#
# Portfolio result:
#   { "holdings": list[output_holding],
#     "total_cost_basis", "total_current_value",
#     "total_gain_loss", "total_return_pct",
#     "weights": { symbol: weight_pct } }


def analyze_portfolio(holdings: list[dict]) -> dict:
    """
    Given a list of holdings dicts, return a full portfolio analysis.

    Parameters
    ----------
    holdings : list of dicts with keys
        symbol    – ticker string, e.g. "AAPL"
        shares    – number of shares held (float)
        buy_price – average cost per share at purchase (float)

    Returns
    -------
    dict  (see schema above)
    """
    if not holdings:
        raise ValueError("Portfolio must contain at least one holding.")

    enriched = []
    total_cost    = 0.0
    total_current = 0.0

    for h in holdings:
        symbol    = str(h["symbol"]).upper().strip()
        shares    = float(h["shares"])
        buy_price = float(h["buy_price"])

        current_price = fetch_current_price(symbol)
        cost_basis    = shares * buy_price
        current_value = shares * current_price
        gain_loss     = current_value - cost_basis
        gain_loss_pct = (gain_loss / cost_basis) * 100.0 if cost_basis else 0.0
        ret_30d       = fetch_return_pct(symbol, days=30)

        total_cost    += cost_basis
        total_current += current_value

        enriched.append({
            "symbol":        symbol,
            "shares":        shares,
            "buy_price":     round(buy_price,     2),
            "current_price": round(current_price, 2),
            "cost_basis":    round(cost_basis,    2),
            "current_value": round(current_value, 2),
            "gain_loss":     round(gain_loss,     2),
            "gain_loss_pct": round(gain_loss_pct, 2),
            "return_30d_pct":round(ret_30d,        2),
        })

    total_gain_loss  = total_current - total_cost
    total_return_pct = (total_gain_loss / total_cost) * 100.0 if total_cost else 0.0

    # Portfolio weight per holding
    weights = {}
    for h in enriched:
        w = (h["current_value"] / total_current * 100.0) if total_current else 0.0
        weights[h["symbol"]] = round(w, 2)

    return {
        "holdings":            enriched,
        "total_cost_basis":    round(total_cost,        2),
        "total_current_value": round(total_current,     2),
        "total_gain_loss":     round(total_gain_loss,   2),
        "total_return_pct":    round(total_return_pct,  2),
        "weights":             weights,
    }


def portfolio_summary_text(portfolio_result: dict) -> str:
    """Return a human-readable one-paragraph summary of the portfolio."""
    r = portfolio_result
    direction = "gained" if r["total_gain_loss"] >= 0 else "lost"
    lines = [
        f"Your portfolio is currently worth ${r['total_current_value']:,.2f} "
        f"against a cost basis of ${r['total_cost_basis']:,.2f}. "
        f"You have {direction} ${abs(r['total_gain_loss']):,.2f} "
        f"({abs(r['total_return_pct']):.2f} %).",
    ]
    for h in r["holdings"]:
        d = "up" if h["gain_loss"] >= 0 else "down"
        lines.append(
            f"  • {h['symbol']}: {h['shares']} shares @ ${h['buy_price']} → "
            f"${h['current_price']} ({d} {abs(h['gain_loss_pct']):.1f} %)"
        )
    return "\n".join(lines)
