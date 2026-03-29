"""
AlphaEcho – Quick Validation Script
Run from the project root:  python test_pipeline.py

Exercises the full agent pipeline without any HTTP server or browser.
All output is printed to the console.
"""

import sys, os, json

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from data.mock_data import SAMPLE_PORTFOLIO
from backend.agents.portfolio_agent      import analyze_portfolio, portfolio_summary_text
from backend.agents.opportunity_agent    import find_opportunities
from backend.agents.counterfactual_agent import generate_counterfactuals
from backend.agents.outcome_agent        import compute_outcomes
from backend.agents.decision_agent       import generate_recommendations
from backend.agents.behavior_agent       import detect_behavioral_mistakes
from backend.agents.timing_agent         import analyze_timing


def separator(title: str) -> None:
    print(f"\n{'='*60}")
    print(f"  {title}")
    print("="*60)


def run():
    holdings = [dict(h) for h in SAMPLE_PORTFOLIO]

    print("\n🚀 AlphaEcho Pipeline Test")
    print("   Sample portfolio:", holdings)

    # ── Portfolio Agent ──────────────────────────────────────────────────────
    separator("1. Portfolio Agent")
    portfolio = analyze_portfolio(holdings)
    print(portfolio_summary_text(portfolio))

    # ── Opportunity Agent ────────────────────────────────────────────────────
    separator("2. Opportunity Agent")
    held_syms    = [h["symbol"] for h in portfolio["holdings"]]
    opportunities = find_opportunities(held_syms)
    print(f"Market avg return : {opportunities['market_avg_return']:+.2f} %")
    print(f"Your avg return   : {opportunities['user_avg_return']:+.2f} %")
    print(f"Alpha vs market   : {opportunities['alpha_vs_market']:+.2f} pp")
    print("\nTop missed opportunities:")
    for m in opportunities["top_missed"]:
        print(f"  #{m['rank']:>2}  {m['symbol']:<6}  {m['return_pct']:+.2f} %")

    # ── Counterfactual Agent ─────────────────────────────────────────────────
    separator("3. Counterfactual Agent")
    counterfactuals = generate_counterfactuals(
        held_syms, portfolio["total_cost_basis"], opportunities["top_missed"]
    )
    for cf in counterfactuals:
        print(f"  {cf['name']:<22}  ${cf['simulated_value']:>10,.2f}  "
              f"({cf['return_pct']:+.2f} %)")

    # ── Outcome Agent ────────────────────────────────────────────────────────
    separator("4. Outcome Agent")
    outcomes = compute_outcomes(portfolio, counterfactuals)
    print(f"Your actual value : ${outcomes['actual']['total_current_value']:,.2f} "
          f"({outcomes['actual']['total_return_pct']:+.2f} %)")
    for cmp in outcomes["comparisons"]:
        sign = "✅" if cmp["outperforms_user"] else "❌"
        print(f"  {sign} {cmp['scenario_name']:<22} "
              f"missed profit: ${cmp['missed_profit']:>+10,.2f}")

    # ── Behavior Agent ───────────────────────────────────────────────────────
    separator("5. Behavior Agent")
    flags = detect_behavioral_mistakes(portfolio)
    if flags:
        for f in flags:
            print(f"  [{f['severity'].upper()}] {f['flag']}")
            print(f"         {f['message']}\n")
    else:
        print("  No behavioral flags detected.")

    # ── Timing Agent ─────────────────────────────────────────────────────────
    separator("6. Timing Agent")
    timing = analyze_timing(portfolio)
    for t in timing:
        print(f"  {t['symbol']}: {t['message']}")

    # ── Decision Agent ───────────────────────────────────────────────────────
    separator("7. Decision Agent")
    recs = generate_recommendations(portfolio, opportunities, outcomes, flags, timing)
    print(f"\nSUMMARY:\n  {recs['summary']}")
    print(f"\nHEALTH SCORE: {recs['score']}/100")
    print("\nRECOMMENDATIONS:")
    for r in recs["recommendations"]:
        print(f"  • {r}")
    print("\nRISK FLAGS:")
    for r in recs["risk_flags"]:
        print(f"  ⚠ {r}")
    print("\nOPPORTUNITIES:")
    for o in recs["opportunities"]:
        print(f"  🚀 {o}")

    print("\n✅ All agents ran successfully!\n")


if __name__ == "__main__":
    run()
