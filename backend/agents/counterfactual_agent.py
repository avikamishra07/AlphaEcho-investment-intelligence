"""
AlphaEcho – Counterfactual Agent
Builds "what-if" alternate portfolios using the same total capital the user deployed.
"""

from __future__ import annotations

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from backend.agents.data_agent import fetch_return_pct, fetch_market_universe


def _simulate_portfolio_return(
    symbols: list[str],
    weights: list[float],      # must sum to 1.0
    total_capital: float,
    days: int = 30,
) -> dict:
    """
    Simulate a hypothetical portfolio given symbols, weights, and total capital.
    Returns cost_basis, simulated_value, return_pct, and per-holding breakdown.
    """
    holdings_out = []
    total_final  = 0.0

    for sym, w in zip(symbols, weights):
        allocated  = total_capital * w
        ret        = fetch_return_pct(sym, days)
        final_val  = allocated * (1 + ret / 100.0)
        total_final += final_val

        holdings_out.append({
            "symbol":     sym,
            "weight_pct": round(w * 100, 2),
            "allocated":  round(allocated,  2),
            "final_val":  round(final_val,  2),
            "return_pct": round(ret,         2),
        })

    ret_pct = ((total_final - total_capital) / total_capital) * 100.0
    return {
        "holdings":       holdings_out,
        "cost_basis":     round(total_capital, 2),
        "simulated_value":round(total_final,   2),
        "return_pct":     round(ret_pct,        2),
    }


def generate_counterfactuals(
    held_symbols: list[str],
    total_capital: float,
    top_opportunities: list[dict],
    days: int = 30,
) -> list[dict]:
    """
    Generate three alternate portfolio scenarios:
      1. "Top-5 Universe"   – equally weighted best 5 stocks in universe
      2. "Balanced Mix"     – 50 % user's best pick + 50 % top-3 missed
      3. "Market ETF"       – 100 % SPY (benchmark)

    Returns list of scenario dicts.
    """
    universe = fetch_market_universe(top_n=20)

    # --- Scenario 1: Top-5 universe picks ---
    top5 = [u["symbol"] for u in universe[:5]]
    scenario1 = _simulate_portfolio_return(
        top5, [0.20] * 5, total_capital, days
    )
    scenario1["name"]        = "Top-5 Universe"
    scenario1["description"] = (
        "Equally split your capital across the 5 best-performing stocks "
        "available in the past 30 days."
    )

    # --- Scenario 2: Balanced mix ---
    # Best user holding by 30-day return
    user_returns = {
        sym: fetch_return_pct(sym, days) for sym in held_symbols
    }
    best_user = max(user_returns, key=lambda k: user_returns[k]) if user_returns else "SPY"
    top3_missed = [o["symbol"] for o in top_opportunities[:3]]
    if not top3_missed:
        top3_missed = ["SPY", "QQQ", "VOO"]

    mix_symbols = [best_user] + top3_missed[:2]         # 1 + 2 = 3 symbols
    mix_weights = [0.50] + [0.25] * 2                    # 50 % + 25 % + 25 %
    # Trim if fewer symbols
    mix_symbols = mix_symbols[:3]
    mix_weights = mix_weights[:len(mix_symbols)]
    # Renormalize
    wsum = sum(mix_weights)
    mix_weights = [w / wsum for w in mix_weights]

    scenario2 = _simulate_portfolio_return(
        mix_symbols, mix_weights, total_capital, days
    )
    scenario2["name"]        = "Balanced Mix"
    scenario2["description"] = (
        f"50 % in your best performer ({best_user}), "
        f"spread the rest across top missed opportunities."
    )

    # --- Scenario 3: Market ETF ---
    scenario3 = _simulate_portfolio_return(
        ["SPY"], [1.0], total_capital, days
    )
    scenario3["name"]        = "Market ETF (SPY)"
    scenario3["description"] = (
        "Park your full capital in SPY, the S&P 500 index ETF, "
        "as a passive benchmark."
    )

    return [scenario1, scenario2, scenario3]
