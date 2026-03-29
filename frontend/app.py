"""
AlphaEcho – Hackathon Dashboard
Full fintech-grade Streamlit UI with all 12 feature requirements.
Run: streamlit run frontend/app.py
"""

from __future__ import annotations
import sys, os, math, random
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import streamlit as st

# ── Page config (MUST be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="AlphaEcho – Find the returns you didn't see",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Optional plotly ───────────────────────────────────────────────────────────
try:
    import plotly.graph_objects as go
    import plotly.express as px
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False

# ── Backend agents ────────────────────────────────────────────────────────────
from backend.agents.portfolio_agent      import analyze_portfolio
from backend.agents.opportunity_agent    import find_opportunities
from backend.agents.counterfactual_agent import generate_counterfactuals
from backend.agents.outcome_agent        import compute_outcomes
from backend.agents.decision_agent       import generate_recommendations
from backend.agents.behavior_agent       import detect_behavioral_mistakes
from backend.agents.timing_agent         import analyze_timing
from data.mock_data                      import SAMPLE_PORTFOLIO, available_symbols

# ═════════════════════════════════════════════════════════════════════════════
# GLOBAL STYLES
# ═════════════════════════════════════════════════════════════════════════════
st.markdown("""
<style>
/* ── Global font & background ──────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* ── Remove default top padding ────────────────────────────────────────── */
.block-container { padding-top: 1rem !important; }

/* ── KPI Card ───────────────────────────────────────────────────────────── */
.kpi-card {
    background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
    border: 1px solid #334155;
    border-radius: 16px;
    padding: 1.2rem 1.4rem;
    text-align: center;
    position: relative;
    overflow: hidden;
}
.kpi-card::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 3px;
}
.kpi-card.green::before  { background: linear-gradient(90deg, #22c55e, #16a34a); }
.kpi-card.blue::before   { background: linear-gradient(90deg, #3b82f6, #1d4ed8); }
.kpi-card.amber::before  { background: linear-gradient(90deg, #f59e0b, #d97706); }
.kpi-card.red::before    { background: linear-gradient(90deg, #ef4444, #dc2626); }
.kpi-card.purple::before { background: linear-gradient(90deg, #a855f7, #7c3aed); }

.kpi-label {
    font-size: 0.72rem; font-weight: 600; letter-spacing: 0.08em;
    text-transform: uppercase; color: #64748b; margin-bottom: 0.4rem;
}
.kpi-value {
    font-size: 1.75rem; font-weight: 800; color: #f1f5f9; line-height: 1;
}
.kpi-sub {
    font-size: 0.78rem; color: #94a3b8; margin-top: 0.3rem;
}
.kpi-value.positive { color: #22c55e; }
.kpi-value.negative { color: #ef4444; }
.kpi-value.amber    { color: #f59e0b; }

/* ── MISSED FORTUNE banner ─────────────────────────────────────────────── */
.missed-banner {
    background: linear-gradient(135deg, #1a0a00 0%, #2d1200 50%, #1a0a00 100%);
    border: 2px solid #f59e0b;
    border-radius: 20px;
    padding: 2rem 2.5rem;
    text-align: center;
    margin: 1rem 0;
    box-shadow: 0 0 40px rgba(245,158,11,0.15);
    animation: pulse-border 3s ease-in-out infinite;
}
@keyframes pulse-border {
    0%, 100% { box-shadow: 0 0 40px rgba(245,158,11,0.15); }
    50%       { box-shadow: 0 0 60px rgba(245,158,11,0.35); }
}
.missed-label   { font-size: 0.85rem; font-weight: 700; letter-spacing: 0.1em;
                  color: #f59e0b; text-transform: uppercase; }
.missed-amount  { font-size: 3.2rem; font-weight: 900; color: #fbbf24;
                  line-height: 1.1; }
.missed-sub     { font-size: 1rem; color: #fcd34d; margin-top: 0.4rem; }

/* ── Section header ─────────────────────────────────────────────────────── */
.section-header {
    font-size: 1.15rem; font-weight: 700; color: #e2e8f0;
    margin: 0.5rem 0 1rem 0;
    display: flex; align-items: center; gap: 0.5rem;
}
.section-header::after {
    content: ''; flex: 1; height: 1px;
    background: linear-gradient(90deg, #334155, transparent);
}

/* ── Strategy card ──────────────────────────────────────────────────────── */
.strategy-card {
    border-radius: 14px; padding: 1.2rem;
    border: 1px solid transparent;
    background: #1e293b;
    transition: transform 0.2s;
}
.strategy-card:hover { transform: translateY(-2px); }
.strategy-card.best  { border-color: #22c55e;
                        box-shadow: 0 0 24px rgba(34,197,94,0.2); }
.strategy-card.safe     { border-top: 3px solid #3b82f6; }
.strategy-card.balanced { border-top: 3px solid #a855f7; }
.strategy-card.aggressive { border-top: 3px solid #22c55e; }
.strategy-name  { font-size: 0.8rem; font-weight: 700; letter-spacing: 0.06em;
                  text-transform: uppercase; color: #94a3b8; }
.strategy-ret   { font-size: 2rem; font-weight: 900; }
.strategy-val   { font-size: 0.9rem; color: #94a3b8; margin-top: 0.2rem; }
.best-badge     { background: #22c55e; color: #000; font-size: 0.65rem;
                  font-weight: 800; padding: 2px 8px; border-radius: 99px;
                  letter-spacing: 0.06em; display: inline-block; margin-bottom: 0.4rem; }

/* ── Side-by-side comparison ────────────────────────────────────────────── */
.compare-box {
    background: #1e293b; border-radius: 16px; padding: 1.5rem;
    text-align: center; border: 1px solid #334155;
}
.compare-box.yours { border-top: 4px solid #3b82f6; }
.compare-box.best  { border-top: 4px solid #22c55e; }
.compare-tag  { font-size: 0.7rem; font-weight: 700; letter-spacing: 0.1em;
                text-transform: uppercase; color: #64748b; margin-bottom: 0.5rem; }
.compare-flow { font-size: 1.1rem; font-weight: 700; color: #e2e8f0; }
.compare-ret  { font-size: 2.2rem; font-weight: 900; margin-top: 0.3rem; }
.compare-ret.pos { color: #22c55e; }
.compare-ret.neg { color: #ef4444; }
.compare-val  { font-size: 0.85rem; color: #94a3b8; }
.vs-divider   { display: flex; align-items: center; justify-content: center;
                font-size: 1.4rem; font-weight: 900; color: #475569; }

/* ── Behavioral insight bullet ──────────────────────────────────────────── */
.insight-item {
    background: #1e293b; border-left: 3px solid #f59e0b;
    border-radius: 0 10px 10px 0; padding: 0.8rem 1rem;
    margin-bottom: 0.6rem; font-size: 0.9rem; color: #cbd5e1;
}
.insight-item strong { color: #fbbf24; }

/* ── Report section ─────────────────────────────────────────────────────── */
.report-block {
    background: #0f172a; border: 1px solid #1e293b;
    border-radius: 12px; padding: 1.2rem 1.5rem; margin-bottom: 0.8rem;
}
.report-title { font-size: 0.75rem; font-weight: 700; letter-spacing: 0.1em;
                text-transform: uppercase; color: #475569; margin-bottom: 0.6rem; }

/* ── Recommendation pill ────────────────────────────────────────────────── */
.rec-pill {
    display: inline-block; background: #1e293b; border: 1px solid #334155;
    border-radius: 8px; padding: 0.55rem 0.9rem; margin: 0.25rem;
    font-size: 0.85rem; color: #cbd5e1;
}
.rec-pill .icon { margin-right: 0.4rem; }

/* ── Reveal button ──────────────────────────────────────────────────────── */
div[data-testid="stButton"] > button[kind="primary"] {
    background: linear-gradient(135deg, #f59e0b, #d97706) !important;
    color: #000 !important; font-weight: 800 !important;
    font-size: 1rem !important; border: none !important;
    border-radius: 12px !important; padding: 0.75rem 2rem !important;
    letter-spacing: 0.03em !important;
    box-shadow: 0 4px 20px rgba(245,158,11,0.4) !important;
    transition: all 0.2s !important;
}
div[data-testid="stButton"] > button[kind="primary"]:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 28px rgba(245,158,11,0.6) !important;
}

/* ── Metric override ────────────────────────────────────────────────────── */
[data-testid="stMetricValue"] { font-size: 1.5rem !important; font-weight: 800 !important; }
[data-testid="stMetricLabel"] { font-size: 0.75rem !important; font-weight: 600 !important;
                                 text-transform: uppercase; letter-spacing: 0.06em; }

/* ── Health bar ─────────────────────────────────────────────────────────── */
.health-bar-wrap { background: #0f172a; border-radius: 12px; padding: 1rem 1.2rem; }
.health-bar-bg   { background: #1e293b; border-radius: 6px; height: 12px;
                   overflow: hidden; margin-top: 8px; }
.health-bar-fill { height: 100%; border-radius: 6px; transition: width 0.6s ease; }
</style>
""", unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ═════════════════════════════════════════════════════════════════════════════

def fmt_inr(val: float) -> str:
    """Format value as ₹ with commas."""
    return f"₹{abs(val):,.0f}"

def fmt_pct(val: float) -> str:
    sign = "+" if val >= 0 else ""
    return f"{sign}{val:.1f}%"

def color_class(val: float) -> str:
    return "positive" if val >= 0 else "negative"

def kpi_card(label: str, value: str, sub: str = "", color: str = "blue") -> str:
    return f"""
    <div class="kpi-card {color}">
      <div class="kpi-label">{label}</div>
      <div class="kpi-value">{value}</div>
      {'<div class="kpi-sub">'+sub+'</div>' if sub else ''}
    </div>"""

def section_header(icon: str, title: str) -> None:
    st.markdown(
        f'<div class="section-header">{icon} {title}</div>',
        unsafe_allow_html=True,
    )

def run_full_analysis(holdings: list[dict]) -> dict:
    portfolio       = analyze_portfolio(holdings)
    held_syms       = [h["symbol"] for h in portfolio["holdings"]]
    opportunities   = find_opportunities(held_syms)
    counterfactuals = generate_counterfactuals(
        held_syms, portfolio["total_cost_basis"], opportunities["top_missed"]
    )
    outcomes        = compute_outcomes(portfolio, counterfactuals)
    behavior        = detect_behavioral_mistakes(portfolio)
    timing          = analyze_timing(portfolio)
    recommendations = generate_recommendations(
        portfolio, opportunities, outcomes, behavior, timing
    )
    return dict(
        portfolio=portfolio, opportunities=opportunities,
        counterfactuals=counterfactuals, outcomes=outcomes,
        behavior=behavior, timing=timing, recommendations=recommendations,
    )


# ── Growth curve simulation ───────────────────────────────────────────────────
def build_growth_curves(
    cost_basis: float,
    actual_return_pct: float,
    alt_return_pct: float,
    days: int = 30,
    months_earlier: int = 0,
) -> tuple[list, list, list]:
    """
    Return (dates, actual_curve, alternate_curve) as lists of floats.
    months_earlier adjusts alternate's effective start (longer compounding).
    """
    rng = random.Random(42)
    dates = [(date.today() - timedelta(days=days - i)).isoformat() for i in range(days + 1)]

    def make_curve(total_ret_pct: float, noise: float = 0.006) -> list[float]:
        daily_drift = total_ret_pct / 100.0 / days
        price = cost_basis
        curve = [round(price, 2)]
        for _ in range(days):
            shock = rng.gauss(0, noise)
            price *= (1 + daily_drift + shock)
            curve.append(round(price, 2))
        return curve

    actual_curve = make_curve(actual_return_pct, 0.008)

    # Time simulation: extra months means more compounding on alternate
    bonus = months_earlier * (alt_return_pct / 100.0 / 12.0)
    alt_curve = make_curve(alt_return_pct + bonus * 100, 0.007)

    return dates, actual_curve, alt_curve


# ── Three strategy definitions ────────────────────────────────────────────────
def build_three_strategies(
    cost_basis: float,
    counterfactuals: list[dict],
    months_earlier: int = 0,
) -> list[dict]:
    """
    Map the 3 counterfactual scenarios to Safe / Balanced / Aggressive labels.
    Adjust final values by time simulation bonus.
    """
    labels = [
        {"label": "Safe",       "icon": "🛡️",  "color": "#3b82f6", "css": "safe"},
        {"label": "Balanced",   "icon": "⚖️",  "color": "#a855f7", "css": "balanced"},
        {"label": "Aggressive", "icon": "🚀",  "color": "#22c55e", "css": "aggressive"},
    ]
    strategies = []
    for i, cf in enumerate(counterfactuals[:3]):
        meta  = labels[i] if i < len(labels) else labels[-1]
        bonus = months_earlier * (cf["return_pct"] / 100.0 / 12.0) * cost_basis
        adj_val = cf["simulated_value"] + bonus
        adj_ret = ((adj_val - cost_basis) / cost_basis) * 100.0
        strategies.append({
            **meta,
            "name":        cf["name"],
            "return_pct":  round(adj_ret, 1),
            "final_value": round(adj_val, 0),
        })
    # Mark best
    best_idx = max(range(len(strategies)), key=lambda i: strategies[i]["return_pct"])
    strategies[best_idx]["is_best"] = True
    return strategies


# ── Behavioral insights engine ────────────────────────────────────────────────
def generate_behavioral_insights(
    portfolio: dict,
    alpha: float,
    behavior_flags: list[dict],
    timing: list[dict],
) -> list[str]:
    insights = []
    n = len(portfolio["holdings"])
    weights = portfolio["weights"]
    holdings = portfolio["holdings"]

    if n <= 2:
        insights.append("<strong>High Concentration Risk:</strong> Only "
            f"{n} position(s) detected. Diversified portfolios typically hold "
            "8–15 uncorrelated assets.")
    if alpha < -5:
        insights.append("<strong>Late Market Entry Pattern:</strong> Your portfolio "
            f"trailed the market by {abs(alpha):.1f} pp — a common sign of entering "
            "positions after momentum had already peaked.")
    max_w = max(weights.values()) if weights else 0
    if max_w > 45:
        sym = max(weights, key=weights.get)
        insights.append(f"<strong>Sector Concentration:</strong> {sym} holds "
            f"{max_w:.0f}% of your capital. Single-stock overweight dramatically "
            "increases drawdown risk.")
    losers = [h for h in holdings if h["gain_loss_pct"] < 0]
    if losers:
        insights.append(f"<strong>Loss Aversion Bias:</strong> {len(losers)} of "
            f"{n} positions are underwater. Holding losing positions hoping for "
            "recovery is a classic behavioural bias (disposition effect).")
    for t in timing:
        if t["flag"] in ("late_entry_high", "late_entry_moderate"):
            insights.append(f"<strong>Suboptimal Entry Timing – {t['symbol']}:</strong> "
                f"You paid {abs(t['late_entry_pct']):.1f}% more than the 30-day low, "
                f"costing ₹{abs(t['extra_gain_missed']):,.0f} in potential gains.")
    for f in behavior_flags:
        if f["flag"] not in ("over_concentration",):  # already covered above
            insights.append(f"<strong>{f['flag'].replace('_',' ').title()}:</strong> "
                + f["message"].split(":")[1].strip() if ":" in f["message"]
                else f["message"])
    if not insights:
        insights.append("<strong>No major behavioural issues detected.</strong> "
            "Your portfolio construction follows reasonable risk principles.")
    return insights


# ── Recommendation pills ──────────────────────────────────────────────────────
STATIC_RECS = [
    ("📊", "Allocate 40% to index funds for stable base returns"),
    ("🌐", "Diversify across 3+ uncorrelated sectors"),
    ("📅", "Use SIP (monthly) instead of lump-sum to reduce timing risk"),
    ("✂️",  "Cap any single stock at 20% of total portfolio"),
    ("⏰", "Set calendar reminders to rebalance every quarter"),
    ("🛡️", "Maintain 10–15% in defensive assets during high-volatility periods"),
]

def build_recommendations(recs_from_agent: list[str]) -> list[tuple[str, str]]:
    combined = [(r[0], r[1]) for r in STATIC_RECS]
    for r in recs_from_agent:
        combined.insert(0, ("💡", r))
    return combined[:8]


# ═════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style='text-align:center;padding:0.5rem 0 1rem 0'>
      <div style='font-size:2rem'>📈</div>
      <div style='font-size:1.3rem;font-weight:900;color:#f1f5f9'>AlphaEcho</div>
      <div style='font-size:0.75rem;color:#64748b;font-style:italic'>
        Find the returns you didn't see
      </div>
    </div>
    """, unsafe_allow_html=True)

    demo_btn = st.button("🚀 Load Demo Portfolio", use_container_width=True)

    st.markdown("---")
    st.markdown("**Your Portfolio**")
    st.caption("Enter up to 8 positions.")

    if "holdings" not in st.session_state or demo_btn:
        st.session_state.holdings = (
            [dict(h) for h in SAMPLE_PORTFOLIO] if demo_btn
            else [{"symbol": "", "shares": 1.0, "buy_price": 100.0}]
        )

    updated: list[dict] = []
    for i, h in enumerate(st.session_state.holdings):
        with st.expander(f"Position {i+1}: {h.get('symbol','—')}", expanded=(i==0)):
            sym = st.text_input("Ticker", value=h.get("symbol",""),
                                key=f"sym_{i}").upper().strip()
            shr = st.number_input("Shares", min_value=0.01,
                                  value=float(h.get("shares", 1.0)),
                                  step=1.0, key=f"sh_{i}")
            bpx = st.number_input("Buy price (₹/$)", min_value=0.01,
                                  value=float(h.get("buy_price", 100.0)),
                                  step=1.0, key=f"bp_{i}")
            updated.append({"symbol": sym, "shares": shr, "buy_price": bpx})

    ca, cr = st.columns(2)
    with ca:
        if st.button("➕", use_container_width=True) and len(updated) < 8:
            st.session_state.holdings.append({"symbol":"","shares":1.0,"buy_price":100.0})
            st.rerun()
    with cr:
        if st.button("➖", use_container_width=True) and len(updated) > 1:
            st.session_state.holdings.pop()
            st.rerun()
    st.session_state.holdings = updated

    st.markdown("---")

    # ── Time simulation slider ───────────────────────────────────────────────
    st.markdown("**⏱ Time Simulation**")
    months_earlier = st.slider(
        "If you invested N months earlier:", 0, 12, 0,
        help="Simulates the effect of an earlier entry date on alternate strategies."
    )
    if months_earlier > 0:
        st.caption(f"📅 Projecting alternate returns with +{months_earlier} months compounding.")

    st.markdown("---")

    reveal_btn = st.button(
        "🔍 REVEAL MY MISSED FORTUNE", type="primary", use_container_width=True
    )


# ═════════════════════════════════════════════════════════════════════════════
# HERO HEADER
# ═════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div style='padding:0.5rem 0 1.5rem 0'>
  <span style='font-size:2rem;font-weight:900;color:#f1f5f9;letter-spacing:-0.02em'>
    AlphaEcho
  </span>
  <span style='font-size:1rem;color:#475569;margin-left:0.8rem;font-weight:400'>
    Counterfactual Investment Intelligence
  </span>
  <div style='font-size:0.9rem;color:#64748b;margin-top:0.2rem;font-style:italic'>
    "What I did vs. What I <em>should</em> have done."
  </div>
</div>
""", unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
# MAIN ANALYSIS FLOW
# ═════════════════════════════════════════════════════════════════════════════
trigger = reveal_btn or "result" in st.session_state

if not trigger:
    # ── Empty-state landing ──────────────────────────────────────────────────
    st.markdown("""
    <div style='background:linear-gradient(135deg,#0f172a,#1e293b);border:1px solid #334155;
                border-radius:20px;padding:3rem 2.5rem;text-align:center;margin-top:1rem'>
      <div style='font-size:3.5rem;margin-bottom:0.8rem'>💸</div>
      <h2 style='color:#f1f5f9;font-size:1.6rem;font-weight:800;margin:0 0 0.6rem 0'>
        Ready to find your missed fortune?
      </h2>
      <p style='color:#94a3b8;max-width:500px;margin:auto;font-size:1rem;line-height:1.6'>
        Enter your portfolio in the sidebar and click
        <b style='color:#fbbf24'>REVEAL MY MISSED FORTUNE</b> —<br>
        or hit <b>Load Demo Portfolio</b> for an instant analysis.
      </p>
      <div style='display:flex;justify-content:center;gap:2rem;margin-top:2rem;flex-wrap:wrap'>
        <div style='text-align:center'>
          <div style='font-size:1.5rem'>📊</div>
          <div style='font-size:0.8rem;color:#64748b;margin-top:0.3rem'>Portfolio Analysis</div>
        </div>
        <div style='text-align:center'>
          <div style='font-size:1.5rem'>🔀</div>
          <div style='font-size:0.8rem;color:#64748b;margin-top:0.3rem'>Counterfactual Strategies</div>
        </div>
        <div style='text-align:center'>
          <div style='font-size:1.5rem'>🧠</div>
          <div style='font-size:0.8rem;color:#64748b;margin-top:0.3rem'>Behavioral Insights</div>
        </div>
        <div style='text-align:center'>
          <div style='font-size:1.5rem'>🎯</div>
          <div style='font-size:0.8rem;color:#64748b;margin-top:0.3rem'>Recommendations</div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# ── Run or re-use cached result ───────────────────────────────────────────────
valid = [h for h in st.session_state.holdings if h.get("symbol")]
if not valid:
    st.error("⚠️  Add at least one ticker in the sidebar.")
    st.stop()

if reveal_btn or "result" not in st.session_state:
    with st.spinner("🤖 AlphaEcho agents working… analysing portfolio, computing counterfactuals…"):
        try:
            st.session_state.result = run_full_analysis(valid)
        except Exception as exc:
            st.error(f"Analysis error: {exc}")
            st.stop()

R    = st.session_state.result
port = R["portfolio"]
opps = R["opportunities"]
cfs  = R["counterfactuals"]
out  = R["outcomes"]
beh  = R["behavior"]
tim  = R["timing"]
recs = R["recommendations"]

# Derived values
cost_basis   = port["total_cost_basis"]
actual_val   = port["total_current_value"]
actual_ret   = port["total_return_pct"]
actual_gl    = port["total_gain_loss"]
alpha        = opps["alpha_vs_market"]
mkt_avg      = opps["market_avg_return"]

strategies   = build_three_strategies(cost_basis, cfs, months_earlier)
best_strat   = next(s for s in strategies if s.get("is_best"))
best_val     = best_strat["final_value"]
best_ret     = best_strat["return_pct"]
missed_abs   = best_val - actual_val
missed_pct   = (missed_abs / cost_basis) * 100.0 if cost_basis else 0

if months_earlier > 0:
    bonus_val = months_earlier * (best_ret / 100.0 / 12.0) * cost_basis
else:
    bonus_val = 0


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 1 – HERO KPI CARDS
# ═════════════════════════════════════════════════════════════════════════════
section_header("📊", "Portfolio Dashboard")

k1, k2, k3, k4, k5 = st.columns(5)

with k1:
    st.markdown(kpi_card(
        "Portfolio Value", fmt_inr(actual_val),
        f"Cost: {fmt_inr(cost_basis)}", "blue"
    ), unsafe_allow_html=True)

with k2:
    color = "green" if actual_ret >= 0 else "red"
    st.markdown(kpi_card(
        "Actual Return", fmt_pct(actual_ret),
        f"P&L: {fmt_inr(actual_gl)}", color
    ), unsafe_allow_html=True)

with k3:
    a_color = "green" if alpha >= 0 else "amber"
    st.markdown(kpi_card(
        "vs Market (Alpha)", fmt_pct(alpha),
        f"Market avg: {fmt_pct(mkt_avg)}", a_color
    ), unsafe_allow_html=True)

with k4:
    st.markdown(kpi_card(
        "Best Alt. Return", fmt_pct(best_ret),
        f"{best_strat['label']} Strategy", "green"
    ), unsafe_allow_html=True)

with k5:
    m_color = "amber" if missed_abs > 0 else "green"
    st.markdown(kpi_card(
        "💸 Missed Profit", fmt_inr(missed_abs),
        f"{fmt_pct(missed_pct)} of capital", m_color
    ), unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 2 – MISSED FORTUNE BANNER
# ═════════════════════════════════════════════════════════════════════════════
if missed_abs > 0:
    time_note = (
        f" (including {fmt_inr(bonus_val)} from {months_earlier}-month earlier entry)"
        if months_earlier > 0 else ""
    )
    st.markdown(f"""
    <div class="missed-banner">
      <div class="missed-label">💸 Missed Opportunity Alert</div>
      <div class="missed-amount">{fmt_inr(missed_abs)}</div>
      <div class="missed-sub">
        You missed <strong>{fmt_inr(missed_abs)}</strong> by not choosing the
        <strong>{best_strat['label']}</strong> strategy{time_note}
      </div>
    </div>
    """, unsafe_allow_html=True)
else:
    st.success("🏆 **You outperformed all modelled alternate strategies — exceptional!**")

st.markdown("<br>", unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 3 – THREE STRATEGIES + SIDE-BY-SIDE COMPARISON
# ═════════════════════════════════════════════════════════════════════════════
section_header("🌍", "Alternate Strategy Universe")

sc1, sc2, sc3 = st.columns(3)
for col, strat in zip([sc1, sc2, sc3], strategies):
    best_badge = '<div class="best-badge">⭐ BEST PICK</div>' if strat.get("is_best") else ""
    ret_color  = "#22c55e" if strat["return_pct"] >= 0 else "#ef4444"
    with col:
        st.markdown(f"""
        <div class="strategy-card {strat['css']} {'best' if strat.get('is_best') else ''}">
          {best_badge}
          <div class="strategy-name">{strat['icon']} {strat['label']} Strategy</div>
          <div class="strategy-name" style='font-size:0.7rem;color:#475569;margin-top:2px'>
            {strat['name']}
          </div>
          <div class="strategy-ret" style='color:{ret_color}'>
            {fmt_pct(strat['return_pct'])}
          </div>
          <div class="strategy-val">Final: {fmt_inr(strat['final_value'])}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Side-by-side comparison ───────────────────────────────────────────────────
section_header("⚖️", "Your Portfolio vs Best Strategy")

col_yours, col_vs, col_best = st.columns([5, 1, 5])

yours_ret_color = "pos" if actual_ret >= 0 else "neg"
best_ret_color  = "pos" if best_ret    >= 0 else "neg"

with col_yours:
    st.markdown(f"""
    <div class="compare-box yours">
      <div class="compare-tag">🧑 Your Portfolio</div>
      <div class="compare-flow">
        {fmt_inr(cost_basis)} → {fmt_inr(actual_val)}
      </div>
      <div class="compare-ret {yours_ret_color}">{fmt_pct(actual_ret)}</div>
      <div class="compare-val">Final Value: {fmt_inr(actual_val)}</div>
    </div>
    """, unsafe_allow_html=True)

with col_vs:
    st.markdown('<div class="vs-divider" style="height:100%">VS</div>',
                unsafe_allow_html=True)

with col_best:
    st.markdown(f"""
    <div class="compare-box best">
      <div class="compare-tag">🏆 {best_strat['label']} Strategy</div>
      <div class="compare-flow">
        {fmt_inr(cost_basis)} → {fmt_inr(best_val)}
      </div>
      <div class="compare-ret {best_ret_color}">{fmt_pct(best_ret)}</div>
      <div class="compare-val">Final Value: {fmt_inr(best_val)}</div>
    </div>
    """, unsafe_allow_html=True)

if missed_abs > 0:
    st.markdown(f"""
    <div style='text-align:center;margin:1rem 0 0.5rem 0'>
      <span style='font-size:1.4rem;font-weight:900;color:#f59e0b'>
        🔥 Missed: {fmt_inr(missed_abs)} ({fmt_pct(missed_pct)})
      </span>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 4 – GROWTH CHART (Actual vs Alternate)
# ═════════════════════════════════════════════════════════════════════════════
section_header("📈", "Actual vs Counterfactual Growth")

dates, actual_curve, alt_curve = build_growth_curves(
    cost_basis, actual_ret, best_ret, days=30, months_earlier=months_earlier
)

if HAS_PLOTLY:
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates, y=actual_curve, mode="lines", name="Your Portfolio",
        line=dict(color="#3b82f6", width=2.5),
        fill="tozeroy", fillcolor="rgba(59,130,246,0.05)",
    ))
    fig.add_trace(go.Scatter(
        x=dates, y=alt_curve, mode="lines", name=f"{best_strat['label']} Strategy",
        line=dict(color="#22c55e", width=2.5, dash="dot"),
        fill="tozeroy", fillcolor="rgba(34,197,94,0.05)",
    ))
    fig.add_hline(
        y=cost_basis, line=dict(color="#475569", width=1, dash="dash"),
        annotation_text="Cost Basis", annotation_position="left",
        annotation_font_color="#475569",
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#94a3b8", family="Inter"),
        height=360,
        xaxis=dict(showgrid=False, tickfont=dict(size=10)),
        yaxis=dict(
            showgrid=True, gridcolor="#1e293b",
            tickprefix="₹", tickformat=",.0f",
        ),
        legend=dict(
            bgcolor="rgba(15,23,42,0.8)", bordercolor="#334155",
            borderwidth=1, x=0.01, y=0.98,
        ),
        hovermode="x unified",
        margin=dict(l=60, r=20, t=20, b=40),
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    chart_data = {
        "Your Portfolio": actual_curve,
        f"{best_strat['label']} Strategy": alt_curve,
    }
    st.line_chart(chart_data)

# ── Time simulation callout ───────────────────────────────────────────────────
if months_earlier > 0:
    proj_val = best_val + bonus_val
    st.info(
        f"⏱ **Time Simulation:** If you had invested in the "
        f"**{best_strat['label']}** strategy **{months_earlier} months earlier**, "
        f"your projected value would be **{fmt_inr(proj_val)}** "
        f"— that's **{fmt_inr(bonus_val)} more** than the 30-day window alone.",
    )

st.markdown("<br>", unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 5 – HOLDINGS TABLE
# ═════════════════════════════════════════════════════════════════════════════
section_header("📋", "Holdings Breakdown")

hdr = st.columns([1.5, 1, 1, 1.2, 1.2, 1.2, 1.2, 1.5])
for col, lbl in zip(hdr, ["Symbol","Shares","Buy ₹","Current ₹",
                            "Cost Basis","Value","Return","Weight"]):
    col.markdown(f"<span style='font-size:0.72rem;font-weight:700;"
                 f"color:#475569;text-transform:uppercase'>{lbl}</span>",
                 unsafe_allow_html=True)

for h in port["holdings"]:
    gl_color = "#22c55e" if h["gain_loss_pct"] >= 0 else "#ef4444"
    w = port["weights"].get(h["symbol"], 0)
    row = st.columns([1.5, 1, 1, 1.2, 1.2, 1.2, 1.2, 1.5])
    row[0].markdown(f"**{h['symbol']}**")
    row[1].write(h["shares"])
    row[2].write(f"₹{h['buy_price']:,.2f}")
    row[3].write(f"₹{h['current_price']:,.2f}")
    row[4].write(f"₹{h['cost_basis']:,.0f}")
    row[5].write(f"₹{h['current_value']:,.0f}")
    row[6].markdown(
        f"<span style='color:{gl_color};font-weight:700'>"
        f"{fmt_pct(h['gain_loss_pct'])}</span>",
        unsafe_allow_html=True,
    )
    # Mini weight bar
    bar_w = int(w)
    row[7].markdown(
        f"<div style='display:flex;align-items:center;gap:6px'>"
        f"<div style='flex:1;background:#1e293b;border-radius:4px;height:8px'>"
        f"<div style='width:{bar_w}%;height:100%;background:#3b82f6;"
        f"border-radius:4px'></div></div>"
        f"<span style='font-size:0.8rem;color:#94a3b8;white-space:nowrap'>{w:.0f}%</span></div>",
        unsafe_allow_html=True,
    )

st.markdown("<br>", unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 6 – BEHAVIORAL INSIGHT ENGINE
# ═════════════════════════════════════════════════════════════════════════════
section_header("🧠", "Behavioral Analysis")

insights = generate_behavioral_insights(port, alpha, beh, tim)

bi1, bi2 = st.columns([3, 2])
with bi1:
    for insight in insights:
        st.markdown(f'<div class="insight-item">⚡ {insight}</div>',
                    unsafe_allow_html=True)

with bi2:
    # Health Score gauge
    score = recs["score"]
    sc_color = ("#22c55e" if score >= 70 else
                "#f59e0b" if score >= 45 else "#ef4444")
    sc_label = ("Strong 💪" if score >= 70 else
                "Average 😐" if score >= 45 else "Weak ⚠️")
    st.markdown(f"""
    <div class="health-bar-wrap">
      <div style='display:flex;justify-content:space-between;align-items:center'>
        <span style='font-size:0.75rem;font-weight:700;color:#64748b;
                     text-transform:uppercase;letter-spacing:0.06em'>
          Portfolio Health
        </span>
        <span style='font-size:1.4rem;font-weight:900;color:{sc_color}'>
          {score}/100
        </span>
      </div>
      <div class="health-bar-bg">
        <div class="health-bar-fill"
             style='width:{score}%;background:{sc_color}'></div>
      </div>
      <div style='text-align:center;margin-top:0.5rem;
                  font-size:0.85rem;color:{sc_color};font-weight:600'>
        {sc_label}
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Alpha vs market pill
    a_color = "#22c55e" if alpha >= 0 else "#ef4444"
    a_label = "Outperforming" if alpha >= 0 else "Underperforming"
    st.markdown(f"""
    <div style='background:#1e293b;border-radius:12px;padding:1rem;
                border:1px solid #334155;text-align:center'>
      <div style='font-size:0.72rem;font-weight:700;color:#64748b;
                  text-transform:uppercase;letter-spacing:0.06em'>
        Alpha vs Market
      </div>
      <div style='font-size:2rem;font-weight:900;color:{a_color}'>
        {fmt_pct(alpha)}
      </div>
      <div style='font-size:0.8rem;color:{a_color}'>{a_label}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 7 – MISSED OPPORTUNITIES (Top missed stocks)
# ═════════════════════════════════════════════════════════════════════════════
section_header("💎", "Missed Market Winners")

top_missed = opps.get("top_missed", [])
if top_missed:
    missed_cols = st.columns(min(len(top_missed), 5))
    for col, m in zip(missed_cols, top_missed):
        ret_c = "#22c55e" if m["return_pct"] >= 0 else "#ef4444"
        with col:
            st.markdown(f"""
            <div style='background:#1e293b;border-radius:12px;padding:1rem;
                        text-align:center;border-top:3px solid {ret_c}'>
              <div style='font-size:1.1rem;font-weight:800;color:#f1f5f9'>
                {m['symbol']}
              </div>
              <div style='font-size:1.6rem;font-weight:900;color:{ret_c}'>
                {fmt_pct(m['return_pct'])}
              </div>
              <div style='font-size:0.7rem;color:#475569'>30d return · Rank #{m['rank']}</div>
            </div>
            """, unsafe_allow_html=True)

    if HAS_PLOTLY and opps["market_universe"]:
        univ     = opps["market_universe"][:15]
        held_set = {h["symbol"] for h in port["holdings"]}
        u_syms   = [u["symbol"] for u in univ]
        u_rets   = [u["return_pct"] for u in univ]
        u_cols   = ["#3b82f6" if s in held_set else
                    ("#22c55e" if r > 0 else "#ef4444")
                    for s, r in zip(u_syms, u_rets)]
        fig2 = go.Figure(go.Bar(
            y=u_syms, x=u_rets, orientation="h",
            marker_color=u_cols,
            text=[f"{r:+.1f}%" for r in u_rets],
            textposition="outside",
        ))
        fig2.update_layout(
            title=dict(text="Market Universe – 30-Day Returns  (🔵 You hold | 🟢 Missed)",
                       font=dict(size=13, color="#94a3b8")),
            xaxis_title="Return (%)",
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#94a3b8"), height=440, showlegend=False,
            margin=dict(l=60, r=80, t=40, b=40),
        )
        st.plotly_chart(fig2, use_container_width=True)

st.markdown("<br>", unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 8 – RECOMMENDATION ENGINE
# ═════════════════════════════════════════════════════════════════════════════
section_header("🎯", "Recommendation Engine")

all_recs = build_recommendations(recs["recommendations"])

pill_html = "".join(
    f'<div class="rec-pill"><span class="icon">{icon}</span>{text}</div>'
    for icon, text in all_recs
)
st.markdown(f'<div style="display:flex;flex-wrap:wrap;gap:0.3rem">{pill_html}</div>',
            unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 9 – AUTO-GENERATED FINANCIAL REPORT
# ═════════════════════════════════════════════════════════════════════════════
section_header("📄", "AlphaEcho Financial Intelligence Report")

today_str = date.today().strftime("%B %d, %Y")

# Header
st.markdown(f"""
<div style='background:linear-gradient(135deg,#0f172a,#1e293b);
            border:1px solid #334155;border-radius:16px;
            padding:1.5rem 2rem;margin-bottom:1rem'>
  <div style='display:flex;justify-content:space-between;align-items:flex-start'>
    <div>
      <div style='font-size:1.3rem;font-weight:900;color:#f1f5f9'>
        📈 AlphaEcho Financial Report
      </div>
      <div style='font-size:0.8rem;color:#475569;margin-top:0.2rem'>
        Generated: {today_str} &nbsp;·&nbsp;
        Engine: Counterfactual AI v1.0 &nbsp;·&nbsp;
        Data: {'Live + Mock' if True else 'Mock'}
      </div>
    </div>
    <div style='text-align:right'>
      <div style='font-size:0.72rem;font-weight:700;color:#475569;
                  text-transform:uppercase'>Health Score</div>
      <div style='font-size:1.8rem;font-weight:900;color:{"#22c55e" if recs["score"]>=70 else "#f59e0b" if recs["score"]>=45 else "#ef4444"}'>
        {recs["score"]}/100
      </div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# Report blocks
report_sections = [
    (
        "1. Portfolio Summary",
        f"""Cost Basis: {fmt_inr(cost_basis)} &nbsp;|&nbsp;
            Current Value: {fmt_inr(actual_val)} &nbsp;|&nbsp;
            Total Return: <b style='color:{"#22c55e" if actual_ret>=0 else "#ef4444"}'>{fmt_pct(actual_ret)}</b><br>
            Holdings: {len(port["holdings"])} positions &nbsp;|&nbsp;
            Alpha vs Market: <b style='color:{"#22c55e" if alpha>=0 else "#ef4444"}'>{fmt_pct(alpha)}</b>"""
    ),
    (
        "2. Missed Opportunity Analysis",
        f"""Best alternate strategy: <b>{best_strat['label']}</b> ({best_strat['name']})<br>
            Alternate return: <b style='color:#22c55e'>{fmt_pct(best_ret)}</b> &nbsp;|&nbsp;
            Alternate value: <b>{fmt_inr(best_val)}</b><br>
            <b style='color:#fbbf24'>Missed Profit: {fmt_inr(missed_abs)} ({fmt_pct(missed_pct)})</b>"""
    ),
    (
        "3. Behavioral Insights",
        "<br>".join(f"• {i}" for i in insights[:4])
    ),
    (
        "4. Best Alternate Strategy Breakdown",
        "<br>".join(
            f"• {s['icon']} <b>{s['label']}</b>: {fmt_pct(s['return_pct'])} → {fmt_inr(s['final_value'])}"
            + (" ⭐ BEST" if s.get("is_best") else "")
            for s in strategies
        )
    ),
    (
        "5. AI Recommendations",
        "<br>".join(f"• {icon} {text}" for icon, text in all_recs[:5])
    ),
]

for title, content in report_sections:
    st.markdown(f"""
    <div class="report-block">
      <div class="report-title">{title}</div>
      <div style='font-size:0.88rem;color:#cbd5e1;line-height:1.7'>{content}</div>
    </div>
    """, unsafe_allow_html=True)

# ── Disclaimer ────────────────────────────────────────────────────────────────
st.markdown("""
<div style='background:#0c1015;border:1px solid #1e293b;border-radius:10px;
            padding:0.8rem 1.2rem;margin-top:0.5rem'>
  <span style='font-size:0.72rem;color:#334155;font-style:italic'>
    ⚠️ <b style='color:#475569'>Disclaimer:</b>
    AlphaEcho is a hackathon demonstration. All analysis uses simplified models
    and may include synthetic mock data. Nothing here constitutes financial advice.
    Past performance does not guarantee future results.
  </span>
</div>
""", unsafe_allow_html=True)

# ── Raw JSON toggle ───────────────────────────────────────────────────────────
with st.expander("🔧 Raw Analysis Data (JSON)", expanded=False):
    st.json(R)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown("""
<div style='text-align:center;padding:1rem 0;border-top:1px solid #1e293b'>
  <span style='color:#1e293b;font-size:0.72rem'>
    AlphaEcho · Counterfactual Investment Intelligence ·
    Built with FastAPI + Streamlit ·
    <em>Find the returns you didn't see.</em>
  </span>
</div>
""", unsafe_allow_html=True)
