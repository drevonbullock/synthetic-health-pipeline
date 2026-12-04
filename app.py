import streamlit as st
import json
import os
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from patient_generator import CONDITIONS
from batch_runner import run_batch

OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

st.set_page_config(
    page_title="Synthetic Health Pipeline",
    page_icon="⚕",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Tangerine Design System ────────────────────────────────────────────────────
st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=DM+Sans:wght@300;400;500;600&display=swap" rel="stylesheet">

<style>
/* ── Base & Typography ───────────────────────────────────────────── */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: #1c2433;
    color: #e5e5e5;
}

h1, h2, h3, h4, h5, h6,
.heading { font-family: 'Space Grotesk', sans-serif; }

/* ── App chrome ──────────────────────────────────────────────────── */
.stApp { background-color: #1c2433; }

/* hide default streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }

/* ── Sidebar ─────────────────────────────────────────────────────── */
[data-testid="stSidebar"] {
    background-color: #2a3040 !important;
    border-right: 1px solid #3d4354 !important;
}
[data-testid="stSidebar"] * { color: #e5e5e5 !important; }

/* sidebar section headers */
[data-testid="stSidebar"] .sidebar-section-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #a3a3a3 !important;
    margin: 1.2rem 0 0.4rem;
}

/* ── Inputs ──────────────────────────────────────────────────────── */
[data-testid="stSelectbox"] > div > div,
[data-testid="stNumberInput"] input,
[data-testid="stSlider"] {
    background-color: #1c2433 !important;
    border: 1px solid #3d4354 !important;
    border-radius: 8px !important;
    color: #e5e5e5 !important;
}

[data-testid="stSelectbox"] > div > div:focus-within,
[data-testid="stNumberInput"] input:focus {
    border-color: #e05d38 !important;
    box-shadow: 0 0 0 2px rgba(224,93,56,0.25) !important;
}

/* slider track */
[data-testid="stSlider"] [data-baseweb="slider"] [role="slider"] {
    background-color: #e05d38 !important;
}
[data-testid="stSlider"] [data-baseweb="slider"] div[style*="background"] {
    background-color: #e05d38 !important;
}

/* ── Buttons ─────────────────────────────────────────────────────── */
.stButton > button {
    background-color: #e05d38 !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    padding: 0.55rem 1.4rem !important;
    transition: background-color 0.15s ease, transform 0.1s ease !important;
}
.stButton > button:hover {
    background-color: #c44e2a !important;
    transform: translateY(-1px) !important;
}
.stButton > button:active {
    transform: translateY(0px) !important;
    background-color: #b04425 !important;
}

/* download buttons same style */
[data-testid="stDownloadButton"] > button {
    background-color: #e05d38 !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    transition: background-color 0.15s ease !important;
}
[data-testid="stDownloadButton"] > button:hover {
    background-color: #c44e2a !important;
}

/* ── Progress bar ────────────────────────────────────────────────── */
[data-testid="stProgressBar"] > div > div {
    background-color: #e05d38 !important;
}
[data-testid="stProgressBar"] > div {
    background-color: #3d4354 !important;
    border-radius: 999px !important;
}

/* ── Tabs ────────────────────────────────────────────────────────── */
[data-testid="stTabs"] [data-baseweb="tab-list"] {
    background-color: #2a3040 !important;
    border-radius: 10px !important;
    padding: 4px !important;
    border: 1px solid #3d4354 !important;
    gap: 2px !important;
}
[data-testid="stTabs"] [data-baseweb="tab"] {
    background-color: transparent !important;
    color: #a3a3a3 !important;
    border-radius: 8px !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-weight: 500 !important;
    font-size: 14px !important;
    padding: 0.45rem 1.2rem !important;
    border: none !important;
    transition: all 0.15s ease !important;
}
[data-testid="stTabs"] [aria-selected="true"] {
    background-color: #e05d38 !important;
    color: #ffffff !important;
}
[data-testid="stTabs"] [data-baseweb="tab"]:hover:not([aria-selected="true"]) {
    color: #e5e5e5 !important;
    background-color: #3d4354 !important;
}

/* ── Dataframe / Table ───────────────────────────────────────────── */
[data-testid="stDataFrame"] {
    border: 1px solid #3d4354 !important;
    border-radius: 10px !important;
    overflow: hidden !important;
}
[data-testid="stDataFrame"] table {
    background-color: #2a3040 !important;
}
[data-testid="stDataFrame"] th {
    background-color: #1c2433 !important;
    color: #a3a3a3 !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 12px !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.06em !important;
}
[data-testid="stDataFrame"] td {
    color: #e5e5e5 !important;
    border-color: #3d4354 !important;
}

/* ── Expander ────────────────────────────────────────────────────── */
[data-testid="stExpander"] {
    background-color: #2a3040 !important;
    border: 1px solid #3d4354 !important;
    border-radius: 10px !important;
}
[data-testid="stExpander"] summary {
    color: #e5e5e5 !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-weight: 500 !important;
}

/* ── Alerts ──────────────────────────────────────────────────────── */
[data-testid="stAlert"] {
    border-radius: 10px !important;
    border-left-width: 4px !important;
}

/* ── Metric ──────────────────────────────────────────────────────── */
[data-testid="stMetric"] {
    background-color: #2a3040;
    border: 1px solid #3d4354;
    border-radius: 12px;
    padding: 1rem 1.2rem;
}
[data-testid="stMetricLabel"] { color: #a3a3a3 !important; font-size: 13px !important; }
[data-testid="stMetricValue"] { color: #e5e5e5 !important; font-family: 'Space Grotesk', sans-serif !important; font-size: 28px !important; font-weight: 700 !important; }

/* ── Spinner ─────────────────────────────────────────────────────── */
[data-testid="stSpinner"] { color: #e05d38 !important; }

/* ── Custom card helpers ─────────────────────────────────────────── */
.tangerine-hero {
    background: linear-gradient(135deg, #2a3040 0%, #1c2433 100%);
    border: 1px solid #3d4354;
    border-radius: 16px;
    padding: 2rem 2.4rem;
    margin-bottom: 1.5rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
}
.tangerine-hero-left h1 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2rem;
    font-weight: 700;
    color: #e5e5e5;
    margin: 0 0 0.2rem;
}
.tangerine-hero-left p {
    font-family: 'DM Sans', sans-serif;
    font-size: 14px;
    color: #a3a3a3;
    margin: 0;
}
.tangerine-hero-badge {
    display: flex;
    align-items: center;
    gap: 8px;
    background-color: rgba(224,93,56,0.15);
    border: 1px solid rgba(224,93,56,0.35);
    border-radius: 999px;
    padding: 6px 14px;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 13px;
    font-weight: 600;
    color: #e05d38;
}
.stat-card {
    background-color: #2a3040;
    border: 1px solid #3d4354;
    border-radius: 12px;
    padding: 1.2rem 1.4rem;
    text-align: center;
}
.stat-card .stat-value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2rem;
    font-weight: 700;
    color: #e05d38;
    line-height: 1.1;
}
.stat-card .stat-label {
    font-family: 'DM Sans', sans-serif;
    font-size: 13px;
    color: #a3a3a3;
    margin-top: 4px;
}
.stat-card .stat-icon {
    font-size: 1.5rem;
    margin-bottom: 6px;
}
.section-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 18px;
    font-weight: 600;
    color: #e5e5e5;
    margin-bottom: 1rem;
}
.badge {
    display: inline-block;
    border-radius: 999px;
    padding: 3px 10px;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 12px;
    font-weight: 600;
}
.badge-green  { background: rgba(34,197,94,0.15);  border: 1px solid rgba(34,197,94,0.4);  color: #22c55e; }
.badge-orange { background: rgba(224,93,56,0.15);  border: 1px solid rgba(224,93,56,0.4);  color: #e05d38; }
.badge-blue   { background: rgba(134,167,200,0.15); border: 1px solid rgba(134,167,200,0.4); color: #86a7c8; }
.badge-amber  { background: rgba(245,158,11,0.15); border: 1px solid rgba(245,158,11,0.4);  color: #f59e0b; }
.badge-muted  { background: rgba(163,163,163,0.1); border: 1px solid rgba(163,163,163,0.3); color: #a3a3a3; }

.log-box {
    background-color: #1c2433;
    border: 1px solid #3d4354;
    border-radius: 10px;
    padding: 1rem 1.2rem;
    font-family: 'DM Sans', monospace;
    font-size: 13px;
    color: #a3a3a3;
    min-height: 260px;
    max-height: 400px;
    overflow-y: auto;
    white-space: pre-wrap;
    line-height: 1.7;
}
.log-line-ok   { color: #22c55e; }
.log-line-err  { color: #ef4444; }
.log-line-info { color: #86a7c8; }

.turn-doctor {
    background-color: rgba(134,167,200,0.1);
    border-left: 3px solid #86a7c8;
    border-radius: 0 8px 8px 0;
    padding: 0.7rem 1rem;
    margin-bottom: 0.6rem;
    font-family: 'DM Sans', sans-serif;
    font-size: 14px;
}
.turn-doctor .speaker-label {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 12px;
    font-weight: 600;
    color: #86a7c8;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 4px;
}
.turn-patient {
    background-color: rgba(224,93,56,0.08);
    border-left: 3px solid #e05d38;
    border-radius: 0 8px 8px 0;
    padding: 0.7rem 1rem;
    margin-bottom: 0.6rem;
    font-family: 'DM Sans', sans-serif;
    font-size: 14px;
}
.turn-patient .speaker-label {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 12px;
    font-weight: 600;
    color: #e05d38;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 4px;
}

.meta-card {
    background-color: #2a3040;
    border: 1px solid #3d4354;
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
}
.meta-card .meta-row {
    display: flex;
    justify-content: space-between;
    margin-bottom: 0.4rem;
}
.meta-card .meta-key {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 12px;
    color: #a3a3a3;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}
.meta-card .meta-val {
    font-family: 'DM Sans', sans-serif;
    font-size: 14px;
    color: #e5e5e5;
    text-align: right;
}

.sidebar-info-box {
    background-color: #1c2433;
    border: 1px solid #3d4354;
    border-radius: 10px;
    padding: 0.8rem 1rem;
    margin-top: 0.5rem;
    font-family: 'DM Sans', sans-serif;
    font-size: 13px;
    color: #a3a3a3;
}
.sidebar-info-box .info-row {
    display: flex;
    justify-content: space-between;
    padding: 3px 0;
}
.sidebar-info-box .info-val {
    color: #86a7c8;
    font-weight: 500;
}

.divider {
    border: none;
    border-top: 1px solid #3d4354;
    margin: 1rem 0;
}

/* bar chart placeholder */
.bar-wrap { margin-bottom: 6px; }
.bar-label {
    font-family: 'DM Sans', sans-serif;
    font-size: 13px;
    color: #a3a3a3;
    margin-bottom: 2px;
    display: flex;
    justify-content: space-between;
}
.bar-track {
    background-color: #3d4354;
    border-radius: 999px;
    height: 10px;
    overflow: hidden;
}
.bar-fill {
    background-color: #e05d38;
    height: 10px;
    border-radius: 999px;
}
</style>
""", unsafe_allow_html=True)

# ── Helpers ────────────────────────────────────────────────────────────────────
def _load_all_batches():
    """Return list of (path, data) for all batch JSON files."""
    files = sorted(OUTPUT_DIR.glob("batch_*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    results = []
    for jf in files:
        try:
            with open(jf) as f:
                results.append((jf, json.load(f)))
        except Exception:
            pass
    return results

def _total_conversations(batches):
    return sum(d.get("total_conversations", 0) for _, d in batches)


# ── Sidebar ────────────────────────────────────────────────────────────────────
api_key = os.environ.get("ANTHROPIC_API_KEY", "")

with st.sidebar:
    st.markdown("""
    <div style="font-family:'Space Grotesk',sans-serif;font-size:17px;font-weight:700;
                color:#e5e5e5;padding:0.6rem 0 1rem;">
        ⚕ SHP Config
    </div>
    """, unsafe_allow_html=True)

    if api_key:
        st.markdown('<span class="badge badge-green">✓ API Key Loaded</span>', unsafe_allow_html=True)
    else:
        # Demo mode: no key means a public read-only demo. Browse + Analytics
        # show the saved sample datasets; generation is switched off so
        # visitors can't spend API credits.
        st.markdown('<span class="badge badge-green">◉ Live Demo</span>', unsafe_allow_html=True)
        st.caption("Showing sample datasets. Generation is turned off in this public demo.")

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<p class="sidebar-section-title">Batch Configuration</p>', unsafe_allow_html=True)

    st.caption("Configure the batch in the Generate tab.")

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<p class="sidebar-section-title">Model Info</p>', unsafe_allow_html=True)
    st.markdown("""
    <div class="sidebar-info-box">
        <div class="info-row"><span>Model</span><span class="info-val">claude-sonnet-4</span></div>
        <div class="info-row"><span>Max Tokens</span><span class="info-val">2,000</span></div>
        <div class="info-row"><span>Min Turns</span><span class="info-val">12–20</span></div>
        <div class="info-row"><span>Output</span><span class="info-val">JSON + CSV</span></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="font-family:'DM Sans',sans-serif;font-size:11px;color:#a3a3a3;text-align:center;padding-top:0.5rem;">
        Built by Drevon Bullock<br>© 2026
    </div>
    """, unsafe_allow_html=True)

# ── Hero Header ────────────────────────────────────────────────────────────────
batches = _load_all_batches()
total_convos = _total_conversations(batches)
total_batches = len(batches)
num_conditions = len(CONDITIONS)
num_languages = 6

st.markdown(f"""
<div class="tangerine-hero">
    <div class="tangerine-hero-left">
        <h1>Synthetic Health Pipeline</h1>
        <p>Doctor-Patient Conversation Generator for AI Training — built by Drevon Bullock</p>
    </div>
    <div class="tangerine-hero-badge">
        ⚕ Production Ready
    </div>
</div>
""", unsafe_allow_html=True)

# ── Stat Cards Row ─────────────────────────────────────────────────────────────
sc1, sc2, sc3, sc4 = st.columns(4)
with sc1:
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-icon">💬</div>
        <div class="stat-value">{total_convos:,}</div>
        <div class="stat-label">Total Generated</div>
    </div>""", unsafe_allow_html=True)
with sc2:
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-icon">📦</div>
        <div class="stat-value">{total_batches}</div>
        <div class="stat-label">Batches Run</div>
    </div>""", unsafe_allow_html=True)
with sc3:
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-icon">🏥</div>
        <div class="stat-value">{num_conditions}</div>
        <div class="stat-label">Conditions Available</div>
    </div>""", unsafe_allow_html=True)
with sc4:
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-icon">🌐</div>
        <div class="stat-value">{num_languages}</div>
        <div class="stat-label">Languages</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)

# ── Tabs ───────────────────────────────────────────────────────────────────────
tab_gen, tab_browse, tab_analytics = st.tabs(["⚡ Generate", "🗂 Browse Datasets", "📊 Analytics"])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — GENERATE
# ══════════════════════════════════════════════════════════════════════════════
with tab_gen:
    col_cfg, col_log = st.columns([1, 1], gap="large")

    with col_cfg:
        st.markdown('<div class="section-title">Batch Settings</div>', unsafe_allow_html=True)

        tab_condition_options = ["Random (all conditions)"] + sorted(CONDITIONS)
        tab_condition = st.selectbox("Condition", tab_condition_options, key="tab_condition")
        condition = None if tab_condition == "Random (all conditions)" else tab_condition

        tab_language = st.selectbox(
            "Language",
            ["English", "Spanish", "French", "Mandarin", "Portuguese"],
            key="tab_language",
        )

        n = st.number_input(
            "Conversations to Generate",
            min_value=1,
            max_value=1000,
            value=50,
            step=1,
            help="Number of doctor-patient conversations to generate in this batch (1–1000)",
        )

        tab_workers = st.slider("Parallel Workers", min_value=1, max_value=10, value=3, key="tab_workers")

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Client Spec</div>', unsafe_allow_html=True)

        spec_client = st.text_input("Client Name", placeholder="e.g. Jen Guggenheim", key="spec_client")
        spec_org    = st.text_input("Organization", placeholder="e.g. C8C.ai", key="spec_org")
        spec_use_case = st.selectbox(
            "Intended Use Case",
            ["AI Model Training", "Benchmarking", "Research", "Software Testing", "Other"],
            key="spec_use_case",
        )
        spec_turn_length = st.selectbox(
            "Desired Turn Length",
            ["Standard (12–16 turns)", "Short (8–12 turns)", "Long (16–20 turns)"],
            key="spec_turn_length",
        )
        _turn_range_map = {
            "Short (8–12 turns)":    "8–12",
            "Standard (12–16 turns)": "12–16",
            "Long (16–20 turns)":    "16–20",
        }

        age_col1, age_col2 = st.columns(2)
        spec_age_min = age_col1.number_input("Min Age", min_value=0, max_value=120, value=18, step=1, key="spec_age_min")
        spec_age_max = age_col2.number_input("Max Age", min_value=0, max_value=120, value=80, step=1, key="spec_age_max")

        spec_gender_mix = st.selectbox(
            "Patient Gender Mix",
            ["Mixed", "Male Only", "Female Only"],
            key="spec_gender_mix",
        )
        spec_instructions = st.text_area(
            "Special Instructions (optional)",
            placeholder="e.g. Focus on post-surgical follow-ups, include cost concerns in every conversation…",
            height=90,
            key="spec_instructions",
        )

        spec = {
            "client_name":        spec_client,
            "organization":       spec_org,
            "use_case":           spec_use_case,
            "turn_length_label":  spec_turn_length,
            "turn_range":         _turn_range_map[spec_turn_length],
            "age_min":            int(spec_age_min),
            "age_max":            int(spec_age_max),
            "gender_mix":         spec_gender_mix,
            "special_instructions": spec_instructions,
        }

        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
        run_clicked = st.button("▶  Run Batch", use_container_width=True, disabled=not api_key)
        if not api_key:
            st.caption("Generation is off in the public demo. Browse the sample datasets in the next tab.")

    with col_log:
        st.markdown('<div class="section-title">Live Output Log</div>', unsafe_allow_html=True)
        log_placeholder = st.empty()
        log_placeholder.markdown('<div class="log-box">Waiting for batch to start…</div>', unsafe_allow_html=True)
        progress_placeholder = st.empty()

    # ── Run logic ───────────────────────────────────────────────────────────
    if run_clicked:
        if not api_key:
            st.error("Set ANTHROPIC_API_KEY in your .env file before running.")
        else:
            log_lines = []

            def _render_log(lines):
                html_lines = []
                for ln in lines[-30:]:
                    if "✓" in ln or "complete" in ln.lower() or "done" in ln.lower():
                        html_lines.append(f'<span class="log-line-ok">{ln}</span>')
                    elif "error" in ln.lower() or "✗" in ln or "fail" in ln.lower():
                        html_lines.append(f'<span class="log-line-err">{ln}</span>')
                    else:
                        html_lines.append(f'<span class="log-line-info">{ln}</span>')
                body = "\n".join(html_lines) if html_lines else "Starting…"
                log_placeholder.markdown(f'<div class="log-box">{body}</div>', unsafe_allow_html=True)

            def progress_callback(done, total, message):
                pct = int((done / total) * 100)
                progress_placeholder.progress(pct)
                log_lines.append(message)
                _render_log(log_lines)

            log_lines.append(f"⚡ Starting batch: {n} conversations | {tab_language} | {tab_condition}")
            _render_log(log_lines)

            with st.spinner(f"Generating {n} conversations…"):
                result = run_batch(
                    n=n,
                    condition=condition,
                    language=tab_language,
                    progress_callback=progress_callback,
                    max_workers=tab_workers,
                    spec=spec,
                )

            progress_placeholder.progress(100)
            log_lines.append(f"✓ Batch {result['batch_id']} complete — {result['generated']} generated, {result['errors']} errors")
            _render_log(log_lines)

            st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

            # Result metrics
            rm1, rm2, rm3, rm4, rm5, rm6 = st.columns(6)
            rm1.metric("Generated", result["generated"])
            rm2.metric("✓ Passed", result.get("passed", result["generated"]))
            rm3.metric("⚠ Flagged", result.get("flagged", 0))
            rm4.metric("Errors", result["errors"])
            rm5.metric("Elapsed", f"{result['elapsed_seconds']}s")
            rm6.metric("Avg/conv", f"{result['avg_seconds_per_conversation']}s")

            st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)

            dl1, dl2 = st.columns(2)
            with open(result["json_path"], "rb") as f:
                dl1.download_button("Download JSON", f, file_name=Path(result["json_path"]).name,
                                    mime="application/json", use_container_width=True, key="dl_json_gen")
            with open(result["csv_path"], "rb") as f:
                dl2.download_button("Download CSV", f, file_name=Path(result["csv_path"]).name,
                                    mime="text/csv", use_container_width=True, key="dl_csv_gen")

            if result.get("flag_log"):
                with st.expander(f"⚠ Quality flags ({len(result['flag_log'])} conversations)"):
                    st.json(result["flag_log"])

            if result["error_log"]:
                with st.expander(f"Error log ({len(result['error_log'])} errors)"):
                    st.json(result["error_log"])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — BROWSE DATASETS
# ══════════════════════════════════════════════════════════════════════════════
with tab_browse:
    batches = _load_all_batches()   # refresh

    if not batches:
        st.info("No batches generated yet. Run a batch in the Generate tab.")
    else:
        # Dataset selector
        st.markdown('<div class="section-title">Select Dataset</div>', unsafe_allow_html=True)
        batch_labels = []
        for jf, d in batches:
            ts = d.get("generated_at", "")[:19].replace("T", " ")
            cnt = d.get("total_conversations", 0)
            batch_labels.append(f"{jf.name}  —  {cnt} conversations  —  {ts}")

        chosen_idx = st.selectbox("Batch", range(len(batch_labels)), format_func=lambda i: batch_labels[i], label_visibility="collapsed")
        chosen_path, chosen_data = batches[chosen_idx]
        conversations = chosen_data.get("conversations", [])

        # Metadata badges
        cond_set = set()
        lang_set = set()
        for c in conversations:
            m = c.get("metadata", {})
            if m.get("condition"):
                cond_set.add(m["condition"])
            if m.get("language"):
                lang_set.add(m["language"])

        badge_html = ""
        badge_html += f'<span class="badge badge-orange">{len(conversations)} conversations</span> '
        for l in sorted(lang_set):
            badge_html += f'<span class="badge badge-blue">{l}</span> '
        badge_html += f'<span class="badge badge-muted">{len(cond_set)} conditions</span> '

        st.markdown(f"<div style='margin:0.6rem 0 1rem'>{badge_html}</div>", unsafe_allow_html=True)

        # Download row
        dl_a, dl_b = st.columns(2)
        with open(chosen_path, "rb") as f:
            dl_a.download_button("Download JSON", f, file_name=chosen_path.name,
                                 mime="application/json", use_container_width=True, key="browse_dl_json")
        csv_path = OUTPUT_DIR / chosen_path.name.replace(".json", ".csv")
        if csv_path.exists():
            with open(csv_path, "rb") as f:
                dl_b.download_button("Download CSV", f, file_name=csv_path.name,
                                     mime="text/csv", use_container_width=True, key="browse_dl_csv")

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

        # Conversation viewer
        if conversations:
            st.markdown('<div class="section-title">Conversation Viewer</div>', unsafe_allow_html=True)
            conv_labels = [
                f"{'⚠' if c.get('quality_score') == 'flag' else '✓'} {c['metadata']['patient_name']} — {c['metadata']['condition']} ({c['turn_count']} turns)"
                for c in conversations
            ]
            sel_idx = st.selectbox("Select conversation", range(len(conv_labels)),
                                   format_func=lambda i: conv_labels[i], label_visibility="collapsed")
            conv = conversations[sel_idx]
            meta = conv["metadata"]

            # Meta badges
            visit_badge = f'<span class="badge badge-blue">{meta.get("visit_type","")}</span>'
            cond_badge  = f'<span class="badge badge-orange">{meta.get("condition","")}</span>'
            lang_badge  = f'<span class="badge badge-muted">{meta.get("language","English")}</span>'
            turns_badge = f'<span class="badge badge-green">{conv["turn_count"]} turns</span>'
            if conv.get("quality_score") == "flag":
                notes_tip = " | ".join(conv.get("quality_notes", []))
                quality_badge = f'<span class="badge badge-amber" title="{notes_tip}">⚠ Flagged</span>'
            else:
                quality_badge = '<span class="badge badge-green">✓ Pass</span>'
            st.markdown(f"<div style='margin-bottom:1rem'>{cond_badge} {visit_badge} {lang_badge} {turns_badge} {quality_badge}</div>",
                        unsafe_allow_html=True)
            if conv.get("quality_score") == "flag" and conv.get("quality_notes"):
                notes_html = "".join(f"<li>{n}</li>" for n in conv["quality_notes"])
                st.markdown(
                    f'<div style="background:#3d2a00;border:1px solid #f59e0b;border-radius:6px;'
                    f'padding:0.6rem 1rem;margin-bottom:1rem;font-family:\'DM Sans\',sans-serif;'
                    f'font-size:13px;color:#f59e0b"><strong>Quality flags:</strong><ul style="margin:0.3rem 0 0 1rem;padding:0">{notes_html}</ul></div>',
                    unsafe_allow_html=True,
                )

            # Patient / Doctor info
            pm1, pm2 = st.columns(2)
            with pm1:
                st.markdown(f"""
                <div class="meta-card">
                    <div class="meta-row"><span class="meta-key">Patient</span><span class="meta-val">{meta.get('patient_name','')} ({meta.get('age','')}yo {meta.get('gender','')})</span></div>
                    <div class="meta-row"><span class="meta-key">Chief Complaint</span><span class="meta-val">{meta.get('chief_complaint','')}</span></div>
                    <div class="meta-row"><span class="meta-key">Medications</span><span class="meta-val">{', '.join(meta.get('current_medications',[]))}</span></div>
                    <div class="meta-row"><span class="meta-key">Allergies</span><span class="meta-val">{meta.get('allergies','')}</span></div>
                </div>
                """, unsafe_allow_html=True)
            with pm2:
                vitals = meta.get("vitals", {})
                st.markdown(f"""
                <div class="meta-card">
                    <div class="meta-row"><span class="meta-key">Doctor</span><span class="meta-val">{meta.get('doctor','')}</span></div>
                    <div class="meta-row"><span class="meta-key">Specialty</span><span class="meta-val">{meta.get('specialty','')}</span></div>
                    <div class="meta-row"><span class="meta-key">Blood Pressure</span><span class="meta-val">{vitals.get('blood_pressure','—')}</span></div>
                    <div class="meta-row"><span class="meta-key">Heart Rate</span><span class="meta-val">{vitals.get('heart_rate','—')}</span></div>
                    <div class="meta-row"><span class="meta-key">BMI</span><span class="meta-val">{vitals.get('bmi','—')}</span></div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

            # Conversation turns
            turns_html = ""
            for turn in conv.get("turns", []):
                role    = turn.get("role", "")
                speaker = turn.get("speaker", role.title())
                text    = turn.get("text", "").replace("<", "&lt;").replace(">", "&gt;")
                if role == "doctor":
                    turns_html += f"""
                    <div class="turn-doctor">
                        <div class="speaker-label">🩺 {speaker}</div>
                        {text}
                    </div>"""
                else:
                    turns_html += f"""
                    <div class="turn-patient">
                        <div class="speaker-label">🧑 {speaker}</div>
                        {text}
                    </div>"""

            st.markdown(turns_html, unsafe_allow_html=True)

            # Clinical summary
            summary = conv.get("clinical_summary", {})
            if summary:
                with st.expander("Clinical Summary"):
                    st.write(f"**Assessment:** {summary.get('assessment','')}")
                    st.write(f"**Plan:** {summary.get('plan','')}")
                    st.write(f"**Follow-up:** {summary.get('follow_up','')}")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — ANALYTICS
# ══════════════════════════════════════════════════════════════════════════════
with tab_analytics:
    batches = _load_all_batches()

    if not batches:
        st.info("No data yet. Generate a batch to see analytics.")
    else:
        # Collect all conversations
        all_convs = []
        for _, d in batches:
            for c in d.get("conversations", []):
                m = c.get("metadata", {})
                all_convs.append({
                    "batch_id":   d.get("batch_id", ""),
                    "patient":    m.get("patient_name", ""),
                    "condition":  m.get("condition", ""),
                    "language":   m.get("language", "English"),
                    "age":        m.get("age", ""),
                    "gender":     m.get("gender", ""),
                    "visit_type": m.get("visit_type", ""),
                    "turns":      c.get("turn_count", 0),
                    "doctor":     m.get("doctor", ""),
                    "specialty":  m.get("specialty", ""),
                })

        df_all = pd.DataFrame(all_convs)

        # Charts row
        ch1, ch2 = st.columns(2, gap="large")

        with ch1:
            st.markdown('<div class="section-title">Condition Distribution</div>', unsafe_allow_html=True)
            if not df_all.empty:
                cond_counts = df_all["condition"].value_counts().head(12)
                max_c = cond_counts.max() if len(cond_counts) else 1
                bars_html = ""
                for cond, cnt in cond_counts.items():
                    pct = int((cnt / max_c) * 100)
                    bars_html += f"""
                    <div class="bar-wrap">
                        <div class="bar-label"><span>{cond}</span><span>{cnt}</span></div>
                        <div class="bar-track"><div class="bar-fill" style="width:{pct}%"></div></div>
                    </div>"""
                st.markdown(f'<div style="background:#2a3040;border:1px solid #3d4354;border-radius:12px;padding:1.2rem">{bars_html}</div>',
                            unsafe_allow_html=True)

        with ch2:
            st.markdown('<div class="section-title">Language Distribution</div>', unsafe_allow_html=True)
            if not df_all.empty:
                lang_counts = df_all["language"].value_counts()
                max_l = lang_counts.max() if len(lang_counts) else 1
                lang_colors = {
                    "English": "#e05d38", "Spanish": "#86a7c8",
                    "French": "#22c55e", "Mandarin": "#f59e0b", "Portuguese": "#a3a3a3",
                }
                bars_html = ""
                for lang, cnt in lang_counts.items():
                    pct = int((cnt / max_l) * 100)
                    color = lang_colors.get(lang, "#e05d38")
                    bars_html += f"""
                    <div class="bar-wrap">
                        <div class="bar-label"><span>{lang}</span><span>{cnt}</span></div>
                        <div class="bar-track"><div class="bar-fill" style="width:{pct}%;background-color:{color}"></div></div>
                    </div>"""
                st.markdown(f'<div style="background:#2a3040;border:1px solid #3d4354;border-radius:12px;padding:1.2rem">{bars_html}</div>',
                            unsafe_allow_html=True)

        st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)

        # Summary metrics
        if not df_all.empty:
            am1, am2, am3, am4 = st.columns(4)
            am1.metric("Total Conversations", f"{len(df_all):,}")
            am2.metric("Unique Conditions", df_all["condition"].nunique())
            am3.metric("Languages", df_all["language"].nunique())
            am4.metric("Avg Turns", f"{df_all['turns'].mean():.1f}")

        st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
        st.markdown('<div class="section-title">Full Dataset Table</div>', unsafe_allow_html=True)

        if not df_all.empty:
            display_df = df_all[["batch_id", "patient", "condition", "language", "age", "gender", "visit_type", "turns", "doctor", "specialty"]]
            st.dataframe(display_df, use_container_width=True, hide_index=True)
