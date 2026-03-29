"""
AlphaEcho – FastAPI Backend
Exposes /analyze, /compare, /recommend, /universe, and /demo endpoints.
"""

from __future__ import annotations

import sys, os
# Make sure the project root is importable
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# ── Agents ──────────────────────────────────────────────────────────────────
from backend.agents.data_agent          import fetch_market_universe
from backend.agents.portfolio_agent     import analyze_portfolio
from backend.agents.opportunity_agent   import find_opportunities
from backend.agents.counterfactual_agent import generate_counterfactuals
from backend.agents.outcome_agent       import compute_outcomes
from backend.agents.decision_agent      import generate_recommendations
from backend.agents.behavior_agent      import detect_behavioral_mistakes
from backend.agents.timing_agent        import analyze_timing
from data.mock_data                     import SAMPLE_PORTFOLIO

# ============================================================================
app = FastAPI(
    title       = "AlphaEcho API",
    description = "Counterfactual Investment Intelligence – Find the returns you didn't see.",
    version     = "1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins  = ["*"],
    allow_methods  = ["*"],
    allow_headers  = ["*"],
)


# ── Request / Response models ────────────────────────────────────────────────

class HoldingInput(BaseModel):
    symbol:    str   = Field(..., example="AAPL")
    shares:    float = Field(..., gt=0, example=10)
    buy_price: float = Field(..., gt=0, example=169.0)


class PortfolioRequest(BaseModel):
    holdings: list[HoldingInput] = Field(..., min_length=1)


# ── Endpoints ────────────────────────────────────────────────────────────────

@app.get("/", tags=["health"])
def root():
    return {"service": "AlphaEcho API", "status": "ok", "version": "1.0.0"}


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}


@app.get("/universe", tags=["market"])
def get_universe():
    """Return the full 30-day return ranking for all tracked symbols."""
    return {"universe": fetch_market_universe(top_n=20)}


@app.get("/demo", tags=["demo"])
def demo():
    """Run a full analysis on the built-in sample portfolio (no input needed)."""
    holdings = [dict(h) for h in SAMPLE_PORTFOLIO]
    return _run_full_analysis(holdings)


@app.post("/analyze", tags=["analysis"])
def analyze(request: PortfolioRequest):
    """
    Analyse the submitted portfolio.
    Returns portfolio summary + behaviour flags + timing analysis.
    """
    holdings = [h.model_dump() for h in request.holdings]
    try:
        portfolio   = analyze_portfolio(holdings)
        behavior    = detect_behavioral_mistakes(portfolio)
        timing      = analyze_timing(portfolio)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "portfolio": portfolio,
        "behavior_flags": behavior,
        "timing_analysis": timing,
    }


@app.post("/compare", tags=["analysis"])
def compare(request: PortfolioRequest):
    """
    Generate counterfactual scenarios and compare them to the user's portfolio.
    """
    holdings = [h.model_dump() for h in request.holdings]
    try:
        portfolio      = analyze_portfolio(holdings)
        held_symbols   = [h["symbol"] for h in portfolio["holdings"]]
        opportunities  = find_opportunities(held_symbols)
        counterfactuals= generate_counterfactuals(
            held_symbols,
            portfolio["total_cost_basis"],
            opportunities["top_missed"],
        )
        outcomes = compute_outcomes(portfolio, counterfactuals)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "portfolio":      portfolio,
        "opportunities":  opportunities,
        "counterfactuals":counterfactuals,
        "outcomes":       outcomes,
    }


@app.post("/recommend", tags=["analysis"])
def recommend(request: PortfolioRequest):
    """
    Run the full agent pipeline and return actionable recommendations.
    """
    holdings = [h.model_dump() for h in request.holdings]
    try:
        result = _run_full_analysis(holdings)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return result


# ── Internal orchestrator ─────────────────────────────────────────────────────

def _run_full_analysis(holdings: list[dict]) -> dict:
    portfolio       = analyze_portfolio(holdings)
    held_symbols    = [h["symbol"] for h in portfolio["holdings"]]
    opportunities   = find_opportunities(held_symbols)
    counterfactuals = generate_counterfactuals(
        held_symbols,
        portfolio["total_cost_basis"],
        opportunities["top_missed"],
    )
    outcomes        = compute_outcomes(portfolio, counterfactuals)
    behavior        = detect_behavioral_mistakes(portfolio)
    timing          = analyze_timing(portfolio)
    recommendations = generate_recommendations(
        portfolio, opportunities, outcomes, behavior, timing
    )

    return {
        "portfolio":        portfolio,
        "opportunities":    opportunities,
        "counterfactuals":  counterfactuals,
        "outcomes":         outcomes,
        "behavior_flags":   behavior,
        "timing_analysis":  timing,
        "recommendations":  recommendations,
    }


# ── Dev runner ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
