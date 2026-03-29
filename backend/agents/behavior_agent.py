"""
AlphaEcho – Behavior Agent
Detects common behavioral finance mistakes in the portfolio.
Rules-based, pure Python.
"""

from __future__ import annotations


def detect_behavioral_mistakes(portfolio_result: dict) -> list[dict]:
    """
    Returns a list of behavioral flag dicts:
      { "flag": str, "severity": "high"|"medium"|"low", "message": str }

    Detected patterns
    -----------------
    1. Over-concentration   – one stock > 50 % of portfolio
    2. Averaging down       – holding at a loss > 15 % (possible value-trap)
    3. Chasing winners      – top holding also has largest weight (momentum chasing)
    4. Neglected diversification – fewer than 3 unique stocks
    5. Holding losers       – more losers than winners by count
    """
    flags = []
    holdings = portfolio_result["holdings"]
    weights  = portfolio_result["weights"]

    if not holdings:
        return flags

    # ── 1. Over-concentration ──────────────────────────────────────────────
    for sym, w in weights.items():
        if w > 50:
            flags.append({
                "flag":     "over_concentration",
                "severity": "high",
                "message":  (
                    f"Behavioral risk: {sym} is {w:.0f} % of your portfolio. "
                    "Heavy concentration increases volatility and single-stock risk. "
                    "Consider diversifying into 5-10 uncorrelated positions."
                ),
            })

    # ── 2. Averaging down / holding deep losses ────────────────────────────
    for h in holdings:
        if h["gain_loss_pct"] < -15:
            flags.append({
                "flag":     "deep_loss_holder",
                "severity": "medium",
                "message":  (
                    f"Behavioral risk: {h['symbol']} is down {abs(h['gain_loss_pct']):.1f} %. "
                    "Holding deep losses hoping for recovery (loss aversion) "
                    "can erode capital. Re-evaluate your original thesis."
                ),
            })

    # ── 3. Neglected diversification ──────────────────────────────────────
    if len(holdings) < 3:
        flags.append({
            "flag":     "under_diversified",
            "severity": "medium",
            "message":  (
                f"Only {len(holdings)} holding(s) detected. "
                "A portfolio with fewer than 3 positions lacks sector diversification. "
                "Spreading across 5+ uncorrelated assets reduces unsystematic risk."
            ),
        })

    # ── 4. Holding more losers than winners ───────────────────────────────
    winners = [h for h in holdings if h["gain_loss"] >= 0]
    losers  = [h for h in holdings if h["gain_loss"] <  0]
    if len(losers) > len(winners) and len(holdings) > 1:
        flags.append({
            "flag":     "net_negative_selection",
            "severity": "low",
            "message":  (
                f"{len(losers)} of {len(holdings)} positions are currently at a loss. "
                "Consider whether your stock-selection criteria need refinement, "
                "and whether any stop-loss rules could protect future capital."
            ),
        })

    # ── 5. Chasing momentum (highest weight = highest gainer) ─────────────
    if len(holdings) >= 2:
        biggest_weight_sym = max(weights, key=weights.get)
        highest_gainer_sym = max(holdings, key=lambda h: h["gain_loss_pct"])["symbol"]
        if biggest_weight_sym == highest_gainer_sym:
            flags.append({
                "flag":     "momentum_chasing",
                "severity": "low",
                "message":  (
                    f"Your largest position ({biggest_weight_sym}) is also your best "
                    "recent performer. Overweighting recent winners (momentum chasing) "
                    "can lead to buying high and selling low in the next cycle."
                ),
            })

    return flags
