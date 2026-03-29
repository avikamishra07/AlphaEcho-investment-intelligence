#!/usr/bin/env bash
set -e

echo ""
echo " ================================================"
echo "  AlphaEcho – Find the returns you didn't see"
echo " ================================================"
echo ""

# Activate venv if present
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    echo "[OK] Virtual environment activated."
else
    echo "[WARN] No venv found. Using system Python."
    echo "       Run: python -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    echo ""
fi

echo "[1/2] Running pipeline validation..."
python test_pipeline.py

echo ""
echo "[2/2] Starting Streamlit frontend..."
echo "      Open http://localhost:8501 in your browser."
echo ""
streamlit run frontend/app.py
