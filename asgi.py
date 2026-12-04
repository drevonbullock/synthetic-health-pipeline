"""ASGI entrypoint so the Streamlit dashboard can run on Vercel (or any ASGI server).

Local:  .venv/bin/uvicorn asgi:app --port 8501
Vercel: picks up `app` from this file (see pyproject.toml).
"""
import streamlit as st

app = st.App("app.py")
