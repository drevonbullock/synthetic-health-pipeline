# Synthetic Health Pipeline — Claude Code Instructions

## Project
Company: Bullock Consulting Group LLC
Owner: Drevon Bullock
Goal: Generate synthetic doctor-patient conversational datasets at production volume
Target client: C8C.ai (Jen Guggenheim) — multilingual conversational datasets for AI model training

## What This Project Does
- Generates medically coherent synthetic doctor-patient conversations via Claude API
- Exports JSON (AI training ready) + CSV (human review ready)
- Runs batches of 1 to 1,000+ conversations unattended
- Streamlit dashboard for configuration, running batches, browsing output, and downloading

## Stack
- Python 3.10+
- Anthropic SDK (anthropic)
- Pandas
- Streamlit
- Entry point: streamlit run app.py
- All generated output goes to /output/ folder (auto-created)

## Key Files
- app.py → Streamlit dashboard
- batch_runner.py → Batch orchestration, parallel execution, JSON + CSV export
- conversation_generator.py → Claude API prompt builder + response parser
- patient_generator.py → Synthetic patient profile factory
- .env → API keys — never commit this file
- output/ → All generated datasets saved here

## Data Structure
Every conversation must include: conversation_id, metadata, turns, clinical_summary, turn_count

## Rules
- Never hardcode API keys — use os.environ.get("ANTHROPIC_API_KEY")
- Load .env at startup
- All output saved to /output/ as both .json and .csv
- Every conversation must be 12-20 turns minimum
- Parallel workers default to 3
- Model: claude-sonnet-4-20250514
- Max tokens per call: 2000

## Build Phases
- Phase 1: Core pipeline — COMPLETE
- Phase 2: Synthea integration — NEXT
- Phase 3: Multilingual support
- Phase 4: Quality scoring agent
- Phase 5: Client delivery package
