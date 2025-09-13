#!/usr/bin/env bash
# activate venv if present
if [ -d "venv" ]; then
  source venv/bin/activate
fi
streamlit run src/ui/streamlit_app.py
