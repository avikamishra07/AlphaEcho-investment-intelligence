# 📈 AlphaEcho
### *"Find the returns you didn't see."*

AlphaEcho is a **Counterfactual Investment AI** that analyses your stock portfolio, identifies what you missed, and quantifies exactly how much profit alternative strategies would have generated.

---

## 🔴 The Problem

Most investors are flying blind. They know their portfolio's total return — but they don't know:
- How that return compares to the best available alternatives
- Which stocks they *should* have held instead
- Whether their entry timing cost them real money
- What behavioural biases are hurting their performance

AlphaEcho answers all of these questions automatically.

---

## 💡 The Solution

AlphaEcho runs **8 specialised AI agents** in a pipeline:

| Agent | Role |
|---|---|
| **Data Agent** | Fetches price data (live via yfinance, or mock fallback) |
| **Portfolio Agent** | Calculates cost basis, current value, and per-holding returns |
| **Opportunity Agent** | Ranks every tracked stock by 30-day return; finds what you missed |
| **Counterfactual Agent** | Builds 3 alternate "what-if" portfolio strategies |
| **Outcome Agent** | Calculates missed profit for each alternate strategy |
| **Decision Agent** | Generates personalised, plain-English recommendations |
| **Behavior Agent** | Detects concentration risk, loss aversion, momentum chasing |
| **Timing Agent** | Compares your entry price to the 30-day low; quantifies timing cost |

---

## 🏗 Architecture

```
AlphaEcho/
│
├── backend/
│   ├── main.py                  # FastAPI server (optional HTTP API)
│   └── agents/
│       ├── data_agent.py        # Price fetching + fallback
│       ├── portfolio_agent.py   # Return calculations
│       ├── opportunity_agent.py # Market universe ranking
│       ├── counterfactual_agent.py  # What-if strategies
│       ├── outcome_agent.py     # Missed profit calculation
│       ├── decision_agent.py    # Recommendation generation
│       ├── behavior_agent.py    # Behavioural bias detection
│       └── timing_agent.py      # Entry timing analysis
│
├── frontend/
│   └── app.py                   # Streamlit UI (main user interface)
│
├── data/
│   └── mock_data.py             # Built-in fallback price data
│
├── test_pipeline.py             # CLI validation script
├── requirements.txt             # All dependencies
└── README.md
```

### Data Flow

```
User Input (portfolio)
        │
        ▼
  [Data Agent] ──── yfinance / mock fallback
        │
        ▼
[Portfolio Agent] ── cost basis, current value, return %
        │
   ┌────┴────┐
   │         │
   ▼         ▼
[Opportunity]  [Behavior Agent]
[Agent]        [Timing Agent]
   │
   ▼
[Counterfactual Agent] ── 3 alternate strategies
        │
        ▼
  [Outcome Agent] ── missed profit calculation
        │
        ▼
 [Decision Agent] ── recommendations + health score
        │
        ▼
  Streamlit UI / FastAPI JSON
```

---

## ⚙️ Setup (Python 3.13+ on Windows)

### Prerequisites
- Python 3.13 or 3.14
- pip

### 1. Clone / unzip the project

```bash
cd AlphaEcho
```

### 2. Create a virtual environment (strongly recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

> **If yfinance fails to install**, the app will automatically fall back to built-in mock data — no action needed.

> **Minimum install** (if you want to skip optional packages):
> ```bash
> pip install fastapi uvicorn pydantic streamlit plotly
> ```

### 4. Validate the pipeline (no server needed)

```bash
python test_pipeline.py
```

Expected output: all 7 agents print their results and `✅ All agents ran successfully!`

---

## 🚀 Running the App

### Option A — Streamlit UI (recommended for demo)

```bash
streamlit run frontend/app.py
```

Opens at `http://localhost:8501` in your browser.

- Click **"Load Demo Portfolio"** for an instant sample analysis
- Or enter your own tickers, shares, and buy prices in the sidebar
- Click **"Analyze Portfolio"**

### Option B — FastAPI Backend (REST API)

```bash
cd AlphaEcho
python -m uvicorn backend.main:app --reload --port 8000
```

API available at `http://localhost:8000`

Interactive docs: `http://localhost:8000/docs`

#### Key endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/demo` | Full analysis of the sample portfolio |
| GET | `/universe` | 30-day return ranking of all tracked stocks |
| POST | `/analyze` | Portfolio summary + behavior + timing |
| POST | `/compare` | Counterfactual comparison |
| POST | `/recommend` | Full pipeline — all agents |

#### Example POST `/recommend`

```bash
curl -X POST http://localhost:8000/recommend \
  -H "Content-Type: application/json" \
  -d '{
    "holdings": [
      {"symbol": "AAPL", "shares": 10, "buy_price": 169.0},
      {"symbol": "TSLA", "shares": 5,  "buy_price": 187.0},
      {"symbol": "JPM",  "shares": 15, "buy_price": 190.0}
    ]
  }'
```

---

## 📊 Sample Output (Demo Portfolio)

```
Portfolio returned +4.43% — 7.76 pp BELOW market average (+8.62%)
Best missed strategy: "Top-5 Universe" → $1,123 more profit

Top missed stocks: NVDA (+30%), MSFT (+24%), GOOGL (+24%)

⚠ JPM is 54% of your portfolio — concentration risk
⚠ TSLA bought $19 above the 30-day low — $94 timing cost
```

---

## 🛡 Dependency Notes (Python 3.13 Safety)

| Library | Status | Fallback |
|---|---|---|
| `fastapi` | ✅ Pure Python wheel | — |
| `uvicorn` | ✅ Pure Python wheel | — |
| `pydantic` | ✅ Pure Python wheel | — |
| `streamlit` | ✅ Pure Python wheel | — |
| `plotly` | ✅ Pure Python wheel | Native Streamlit charts |
| `yfinance` | ⚠️ Optional | Built-in mock data |
| pandas / numpy | 🚫 **Not used** | Pure Python dicts/lists |

**No C extension compilation required.**

---

## 🎨 UI Features

- Portfolio scorecard with health score gauge (0–100)
- Counterfactual bar chart (your portfolio vs 3 alternates)
- Market universe horizontal bar chart (held vs missed)
- Per-holding entry timing analysis
- Behavioural bias flags with severity levels
- Actionable recommendations panel
- Raw JSON export (expandable)

---

## ⚠️ Disclaimer

AlphaEcho is a hackathon demonstration project. All analysis uses simplified models and (when live data is unavailable) synthetic mock data. **Nothing here constitutes financial advice.**

---

## 👥 Built With

- [FastAPI](https://fastapi.tiangolo.com/) — Backend API
- [Streamlit](https://streamlit.io/) — Frontend UI
- [Plotly](https://plotly.com/) — Charts
- [yfinance](https://github.com/ranaroussi/yfinance) — Optional live data
- Pure Python — Agent logic, zero heavy dependencies
