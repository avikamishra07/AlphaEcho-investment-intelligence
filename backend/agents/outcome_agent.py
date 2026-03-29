"""
AlphaEcho – Outcome Agent
Computes the difference between each counterfactual scenario and the user's actual portfolio.
"""

from __future__ import annotations


def compute_outcomes(
    actual_portfolio: dict,
    counterfactuals:  list[dict],
) -> dict:
    """
    Compare each counterfactual scenario against the user's real portfolio.

    Parameters
    ----------
    actual_portfolio   : result from portfolio_agent.analyze_portfolio()
    counterfactuals    : list of scenario dicts from counterfactual_agent

    Returns
    -------
    {
      "actual": { total_cost_basis, total_current_value, total_return_pct },
      "comparisons": [
          {
            "scenario_name",
            "scenario_return_pct",
            "scenario_value",
            "missed_profit",          # scenario_value - actual_value (positive = missed)
            "missed_profit_pct",      # relative to cost basis
            "outperforms_user": bool,
            "description",
          }, ...
      ],
      "best_scenario_name": str,
      "max_missed_profit":  float,
    }
    """
    actual_value      = actual_portfolio["total_current_value"]
    actual_cost       = actual_portfolio["total_cost_basis"]
    actual_return_pct = actual_portfolio["total_return_pct"]

    comparisons = []
    for cf in counterfactuals:
        cf_value  = cf["simulated_value"]
        cf_return = cf["return_pct"]
        missed    = cf_value - actual_value
        missed_pct = (missed / actual_cost * 100.0) if actual_cost else 0.0

        comparisons.append({
            "scenario_name":      cf["name"],
            "scenario_return_pct":round(cf_return,  2),
            "scenario_value":     round(cf_value,   2),
            "missed_profit":      round(missed,      2),
            "missed_profit_pct":  round(missed_pct, 2),
            "outperforms_user":   cf_value > actual_value,
            "description":        cf.get("description", ""),
        })

    # Best scenario by final value
    best = max(comparisons, key=lambda c: c["scenario_value"])

    return {
        "actual": {
            "total_cost_basis":    actual_cost,
            "total_current_value": actual_value,
            "total_return_pct":    actual_return_pct,
        },
        "comparisons":       comparisons,
        "best_scenario_name":best["scenario_name"],
        "max_missed_profit": best["missed_profit"],
    }
