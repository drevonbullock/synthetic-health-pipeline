# Synthetic Health Pipeline

**Real-sounding doctor visits, made by AI, so other AI can learn from them. No real patient data, ever.**

**Live demo:** https://synthetic-health-pipeline.vercel.app · **Portfolio:** https://bullock-ai-portfolio.vercel.app

![Synthetic Health Pipeline overview](docs/screenshot-home.webp)

## What it does

Pick a health condition and a language. The pipeline:

1. **Makes up a patient:** age, sex, complaint, medications, allergies and vitals, all synthetic.
2. **Writes the whole visit** between doctor and patient with Claude: 12–20 turns, with a clinical summary, a plan and a follow-up.
3. **Checks it** for structure and turn count, and flags any visit that fails.
4. **Saves it** as JSON (training-ready) and CSV (human review).

Batches run unattended from 1 to 1,000+ visits, with parallel workers.

![A generated visit: patient chart on the left, full conversation on the right](docs/screenshot-visit.webp)

## Numbers from the public demo

| | |
|---|---|
| Visits generated | 84 |
| Health conditions | 28 |
| Languages | 5 (English, Spanish, French, Mandarin, Portuguese) |
| Average lines per visit | 17.7 |

## Stack

Python · Anthropic SDK · Pandas · Streamlit · Vercel (ASGI)

## Run locally

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...
streamlit run app.py
```

Generation is turned off in the public demo because it uses a paid API key. Browsing the generated visits works.

Built by Drevon Bullock.
