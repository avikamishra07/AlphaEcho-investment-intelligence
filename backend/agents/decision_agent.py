"""
AlphaEcho – Decision Agent
Generates plain-English investment recommendations based on portfolio analysis.
"""

from __future__ import annotations


def generate_recommendations(
    portfolio_result:   dict,
    opportunity_result: dict,
    outcome_result:     dict,
    behavior_flags:     list[dict],
    timing_flags:       list[dict],
) -> dict:
    recs: list[str] = []
    risks: list[str] = []
    opps: list[str] = []

    actual      = outcome_result["actual"]
    ret_pct     = actual["total_return_pct"]
    best_cf     = outcome_result["best_scenario_name"]
    missed_usd  = outcome_result["max_missed_profit"]
    mkt_avg     = opportunity_result["market_avg_return"]
    alpha       = opportunity_result["alpha_vs_market"]

    # Performance summary
    perf_adj = "above" if alpha >= 0 else "below"
    summary = (
        f"Your portfolio returned {ret_pct:+.2f}% over the past 30 days, "
        f"which is {abs(alpha):.2f} pp {perf_adj} the market average "
        f"({mkt_avg:+.2f}%). "
    )
    if missed_usd > 0:
        summary += (
            f"The best alternate strategy ('{best_cf}') could have yielded "
            f"${missed_usd:,.0f} more in profit."
        )
    else:
        summary += "You outperformed all modelled counterfactual strategies — well done!"

    # 1. Under-performance vs market
    if alpha < -2:
        recs.append(
            "Consider adding broad market exposure (e.g., SPY or QQQ) to "
            "anchor the portfolio near market returns before making concentrated bets."
        )

    # 2. Top missed stocks
    top_missed = opportunity_result.get("top_missed", [])
    if top_missed:
        names = ", ".join(m["symbol"] for m in top_missed[:3])
        avg_r = sum(m["return_pct"] for m in top_missed[:3]) / len(top_missed[:3])
        opps.append(
            f"Top 30-day performers you didn't hold: {names} "
            f"(avg return {avg_r:+.1f}%). Research these for potential future entry."
        )

    # 3. Concentration risk
    weights = portfolio_result["weights"]
    max_sym, max_w = max(weights.items(), key=lambda kv: kv[1])
    if max_w > 50:
        risks.append(
            f"{max_sym} represents {max_w:.0f}% of your portfolio. "
            "Concentration above 50% amplifies single-stock risk — "
            "consider trimming and diversifying."
        )

    # 4. Worst performer
    holdings = portfolio_result["holdings"]
    worst = min(holdings, key=lambda h: h["gain_loss_pct"])
    if worst["gain_loss_pct"] < -5:
        risks.append(
            f"{worst['symbol']} is your worst performer at "
            f"{worst['gain_loss_pct']:.1f}%. Revisit your thesis; "
            "set a stop-loss if conviction has decreased."
        )

    # 5. Best performer - lock in gains?
    best_h = max(holdings, key=lambda h: h["gain_loss_pct"])
    if best_h["gain_loss_pct"] > 20:
        recs.append(
            f"{best_h['symbol']} is up {best_h['gain_loss_pct']:.1f}%. "
            "Consider taking partial profits to de-risk while staying exposed to upside."
        )

    # 6. Behavior flags
    for flag in behavior_flags:
        risks.append(flag["message"])

    # 7. Timing suggestions
    for flag in timing_flags:
        opps.append(flag["message"])

    # Portfolio health score
    score = 60
    score += min(20, max(-20, int(alpha * 2)))
    if max_w > 60:
        score -= 10
    if max_w < 40:
        score += 5
    if worst["gain_loss_pct"] < -10:
        score -= 10
    if best_h["gain_loss_pct"] > 15:
        score += 5
    score = max(0, min(100, score))

    return {
        "summary":         summary,
        "recommendations": recs  or ["Portfolio looks broadly reasonable for the period."],
        "risk_flags":      risks or ["No major risk flags detected."],
        "opportunities":   opps  or ["Continue monitoring the market for entry points."],
        "score":           score,
    }
