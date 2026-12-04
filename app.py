import streamlit as st
import json
import os
import re
from datetime import datetime
from html import escape
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

load_dotenv()

from patient_generator import CONDITIONS
from batch_runner import run_batch

ROOT = Path(__file__).parent
OUTPUT_DIR = ROOT / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

GITHUB_URL = "https://github.com/drevonbullock/synthetic-health-pipeline"
LANGUAGES = ["English", "Spanish", "French", "Mandarin", "Portuguese"]

st.set_page_config(
    page_title="Synthetic Health Pipeline · Drevon Bullock",
    page_icon=str(ROOT / "static" / "favicon.png"),
    layout="wide",
    initial_sidebar_state="collapsed",
)

api_key = os.environ.get("ANTHROPIC_API_KEY", "")
DEMO = not api_key  # no key = public read-only demo, generation switched off


# ── Helpers ────────────────────────────────────────────────────────────────────
def html(markup: str):
    """Render raw HTML. Lines are left-stripped so Markdown never reads
    indented HTML as a code block."""
    st.markdown("\n".join(line.strip() for line in markup.splitlines()), unsafe_allow_html=True)


def load_css():
    css = (ROOT / "styles.css").read_text()
    # Minify to one line: a blank line would end Markdown's HTML block and
    # dump the rest of the CSS onto the page as text.
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css).strip()
    st.markdown(
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&'
        'family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet">'
        f"<style>{css}</style>",
        unsafe_allow_html=True,
    )


@st.cache_data(ttl=60)
def load_all_batches():
    """Return list of (path_str, data) for all batch JSON files, newest first."""
    files = sorted(OUTPUT_DIR.glob("batch_*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    results = []
    for jf in files:
        try:
            with open(jf) as f:
                results.append((str(jf), json.load(f)))
        except Exception:
            pass
    return results


def nice_date(iso: str) -> str:
    try:
        return datetime.fromisoformat(iso[:19]).strftime("%b %-d, %Y")
    except Exception:
        return iso[:10]


def initials(name: str) -> str:
    parts = [p for p in name.replace("Dr.", "").replace("Dra.", "").split() if p]
    return "".join(p[0] for p in parts[:2]).upper() or "?"


def chat_html(turns) -> str:
    out = ['<div class="chat">']
    for i, t in enumerate(turns):
        role = "doctor" if t.get("role") == "doctor" else "patient"
        speaker = escape(t.get("speaker", role.title()))
        text = escape(t.get("text", ""))
        delay = min(i, 8) * 45
        out.append(
            f'<div class="msg {role} rise" style="--d:{delay}ms">'
            f'<div class="avatar">{initials(t.get("speaker", role))}</div>'
            f'<div class="bubble"><span class="who">{speaker}</span>{text}</div></div>'
        )
    out.append("</div>")
    return "".join(out)


def bars_html(counts, dim=False, limit=None) -> str:
    items = list(counts.items())[:limit] if limit else list(counts.items())
    top = max((c for _, c in items), default=1)
    rows = []
    for i, (label, c) in enumerate(items):
        rows.append(
            f'<div class="bar"><div class="bar-top"><span>{escape(str(label))}</span>'
            f'<span class="num">{c}</span></div><div class="track">'
            f'<div class="fill{" dim" if dim else ""}" style="width:{c / top * 100:.1f}%;animation-delay:{i * 40}ms"></div>'
            f"</div></div>"
        )
    return "".join(rows)


def quality_tag(conv) -> str:
    q = conv.get("quality_score")
    if q == "pass":
        return '<span class="tag ok">Passed check</span>'
    if q == "flag":
        return '<span class="tag accent">Flagged</span>'
    return '<span class="tag">Made before checks were added</span>'


# ── Data ───────────────────────────────────────────────────────────────────────
load_css()
batches = load_all_batches()
all_convs = [c for _, d in batches for c in d.get("conversations", [])]
total_convos = len(all_convs)
avg_turns = (sum(c.get("turn_count", 0) for c in all_convs) / total_convos) if total_convos else 0

# ── Top bar + hero ─────────────────────────────────────────────────────────────
PULSE_SVG = (
    '<svg width="26" height="26" viewBox="0 0 26 26" fill="none" aria-hidden="true">'
    '<rect x="0.5" y="0.5" width="25" height="25" rx="7.5" fill="rgba(226,100,63,0.12)" stroke="rgba(226,100,63,0.4)"/>'
    '<path d="M5 13.5h4l2-5 3.2 9 2.2-6 1.1 2H21" stroke="#e2643f" stroke-width="1.7" '
    'stroke-linecap="round" stroke-linejoin="round"/></svg>'
)

status = "Live demo" if DEMO else "Generator online"

# The example visit used in the hero card and the Overview preview.
sample = next(
    (c for c in all_convs if c["metadata"].get("condition") == "Migraine" and c["metadata"].get("language") == "English"),
    all_convs[0] if all_convs else None,
)


def file_card(conv) -> str:
    if not conv:
        return ""
    m = conv["metadata"]
    first_line = escape(conv["turns"][0]["text"][:34].rsplit(" ", 1)[0] + "…") if conv.get("turns") else ""
    check = {"pass": "passed", "flag": "flagged"}.get(conv.get("quality_score"), "not checked")
    body = (
        '{<br>'
        f'&#160;&#160;<span class="k">"patient"</span>: <span class="s">"{escape(m["patient_name"])}"</span>,<br>'
        f'&#160;&#160;<span class="k">"age"</span>: <span class="n">{m["age"]}</span>,<br>'
        f'&#160;&#160;<span class="k">"condition"</span>: <span class="s">"{escape(m["condition"])}"</span>,<br>'
        f'&#160;&#160;<span class="k">"language"</span>: <span class="s">"{escape(m["language"])}"</span>,<br>'
        f'&#160;&#160;<span class="k">"lines"</span>: <span class="n">{conv["turn_count"]}</span>,<br>'
        f'&#160;&#160;<span class="k">"first_line"</span>: <span class="s">"{first_line}"</span>,<br>'
        f'&#160;&#160;<span class="k">"check"</span>: <span class="ok">"{check}"</span><br>'
        '}'
    )
    return (
        '<div class="file-stack rise" style="--d:340ms" aria-hidden="true">'
        '<div class="file back2"></div><div class="file back"></div>'
        '<div class="file"><div class="file-bar">'
        f'<span class="name">patient_{escape(str(m.get("patient_id", "")))}.json</span>'
        '<span class="dots"><i></i><i></i><i></i></span></div>'
        f'<div class="code">{body}</div></div></div>'
    )


html(f"""
<nav class="topbar rise">
  <div class="brand">{PULSE_SVG}<span>Synthetic Health Pipeline</span></div>
  <div class="topbar-right">
    <span class="status"><i></i>{status}</span>
    <a class="toplink" href="{GITHUB_URL}" target="_blank" rel="noopener">View code ↗</a>
  </div>
</nav>
<div class="hero-wrap">
<section class="hero">
  <p class="eyebrow rise" style="--d:60ms">Training data for medical AI</p>
  <h1 class="rise" style="--d:120ms">Real-sounding doctor visits, <em>made by AI</em>, so other AI can learn from them.</h1>
  <p class="lede rise" style="--d:200ms">Pick a health problem and a language. It makes up a patient, writes the whole visit
  between the doctor and the patient, checks it, and saves it as files that are ready to use.
  No real patient data, ever.</p>
</section>
{file_card(next((c for c in all_convs if c.get('quality_score') == 'pass'), sample))}
</div>
<div class="stats rise" style="--d:280ms">
  <div class="stat"><span class="num">{total_convos:,}</span><span class="lbl">doctor visits made so far</span></div>
  <div class="stat"><span class="num">{len(CONDITIONS)}</span><span class="lbl">health conditions</span></div>
  <div class="stat"><span class="num">{len(LANGUAGES)}</span><span class="lbl">languages</span></div>
  <div class="stat"><span class="num">{avg_turns:.1f}</span><span class="lbl">lines of talk per visit</span></div>
</div>
""")

tab_overview, tab_browse, tab_analytics, tab_gen = st.tabs(
    ["Overview", "Read the visits", "The numbers", "Make new visits"]
)

# ══════════════════════════════════════════════════════════════════════════════
# TAB: OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════
with tab_overview:
    html("""
    <p class="h2">What it does</p>
    <p class="sub">Four steps, start to finish. You can run one visit or a thousand.</p>
    <div class="steps">
      <div class="step rise" style="--d:0ms"><span class="idx">01</span>
        <h4>Makes up a patient</h4>
        <p>Name, age, health problem, medicines, blood pressure. Nobody real.</p></div>
      <div class="step rise" style="--d:80ms"><span class="idx">02</span>
        <h4>Writes the visit</h4>
        <p>Claude writes 15 to 20 lines of talk between the doctor and the patient.</p></div>
      <div class="step rise" style="--d:160ms"><span class="idx">03</span>
        <h4>Checks the work</h4>
        <p>Every visit is checked: long enough, both people talk, and the doctor's notes are complete.</p></div>
      <div class="step rise" style="--d:240ms"><span class="idx">04</span>
        <h4>Saves the files</h4>
        <p>One file built for training AI, and one spreadsheet a person can read.</p></div>
    </div>
    <div class="spacer"></div>
    """)

    left, right = st.columns([1, 1.25], gap="large")
    with left:
        html("""
        <div class="why">
          <div class="h2" style="margin-bottom:0.9rem">Why it matters</div>
          <p>Medical AI needs a lot of doctor visits to learn how to talk with patients.
          <strong>Real visits are private</strong>, so they're hard to get and risky to use.</p>
          <p>These visits are made up from scratch. They sound real, follow how doctors actually work,
          and come out in English, Spanish, French, Mandarin or Portuguese.</p>
          <p>So a team can get <strong>hundreds of clean, safe examples overnight</strong>
          instead of waiting months for real ones.</p>
          <p class="label" style="margin-top:1.6rem">Built with</p>
          <div class="stack">
            <span class="chip">Claude by Anthropic</span><span class="chip">Python</span>
            <span class="chip">Streamlit</span><span class="chip">Pandas</span><span class="chip">Vercel</span>
          </div>
        </div>
        """)
    with right:
        if sample:
            m = sample["metadata"]
            html(f"""
            <p class="label">A real example from the data · {escape(m['patient_name'])}, {m['age']}, {escape(m['condition'])}</p>
            <div class="chat-preview">{chat_html(sample.get('turns', [])[:4])}</div>
            <p class="more">That's 4 of {sample.get('turn_count', 0)} lines. Open <b>Read the visits</b> to see every one in full.</p>
            """)

# ══════════════════════════════════════════════════════════════════════════════
# TAB: READ THE VISITS
# ══════════════════════════════════════════════════════════════════════════════
with tab_browse:
    if not batches:
        html('<div class="notice"><p><strong>No visits yet.</strong> Make a batch in the "Make new visits" tab and it will show up here.</p></div>')
    else:
        html("""
        <p class="h2">Read the visits</p>
        <p class="sub">Pick a batch, then pick a visit. The patient's chart is on the left, the full conversation on the right.</p>
        """)
        b1, b2 = st.columns([1, 1.25], gap="large")
        with b1:
            batch_labels = []
            for _, d in batches:
                langs = sorted({c["metadata"].get("language", "English") for c in d.get("conversations", [])})
                batch_labels.append(
                    f"{nice_date(d.get('generated_at', ''))} · {d.get('total_conversations', 0)} visits · {', '.join(langs)}"
                )
            chosen_idx = st.selectbox("Batch", range(len(batch_labels)), format_func=lambda i: batch_labels[i])
            chosen_path, chosen_data = batches[chosen_idx]
            chosen_path = Path(chosen_path)
            conversations = chosen_data.get("conversations", [])
        with b2:
            conv_labels = [
                f"{c['metadata']['patient_name']} · {c['metadata']['condition']} · {c['turn_count']} lines"
                for c in conversations
            ]
            sel_idx = st.selectbox("Visit", range(len(conv_labels)), format_func=lambda i: conv_labels[i])

        conv = conversations[sel_idx]
        meta = conv["metadata"]
        vitals = meta.get("vitals", {})
        summary = conv.get("clinical_summary", {}) or {}
        meds = ", ".join(meta.get("current_medications", [])) or "None"

        html(f"""
        <div class="tags">
          <span class="tag accent">{escape(meta.get('condition', ''))}</span>
          <span class="tag">{escape(meta.get('visit_type', ''))}</span>
          <span class="tag">{escape(meta.get('language', 'English'))}</span>
          <span class="tag">{conv['turn_count']} lines</span>
          {quality_tag(conv)}
        </div>
        """)
        if conv.get("quality_score") == "flag" and conv.get("quality_notes"):
            notes = "".join(f"<li>{escape(n)}</li>" for n in conv["quality_notes"])
            html(f'<div class="notice"><p><strong>Why this one was flagged</strong></p><ul>{notes}</ul></div>')

        c_left, c_right = st.columns([1, 1.25], gap="large")
        with c_left:
            def vrow(k, v):
                return f'<div class="row"><span class="k">{k}</span><span class="v num">{escape(str(v))}</span></div>'

            summary_html = ""
            for key, label in (("assessment", "What the doctor found"), ("plan", "The plan"), ("follow_up", "Next visit")):
                if summary.get(key):
                    summary_html += f'<span class="k">{label}</span><p>{escape(summary[key])}</p>'

            html(f"""
            <div class="chart rise">
              <div class="chart-head">
                <div class="avatar">{initials(meta.get('patient_name', ''))}</div>
                <div><div class="chart-name">{escape(meta.get('patient_name', ''))}</div>
                <div class="chart-meta">{meta.get('age', '')} years old · {escape(meta.get('gender', ''))}</div></div>
              </div>
              <div class="row"><span class="k">Came in for</span><span class="v">{escape(meta.get('chief_complaint', ''))}</span></div>
              <div class="row"><span class="k">Medicines</span><span class="v">{escape(meds)}</span></div>
              <div class="row"><span class="k">Allergies</span><span class="v">{escape(str(meta.get('allergies', '')))}</span></div>
              <div class="row"><span class="k">Doctor</span><span class="v">{escape(meta.get('doctor', ''))}, {escape(meta.get('specialty', ''))}</span></div>
              <p class="chart-section">Vitals</p>
              {vrow("Blood pressure", vitals.get('blood_pressure', 'Not recorded'))}
              {vrow("Heart rate", vitals.get('heart_rate', 'Not recorded'))}
              {vrow("Temperature", vitals.get('temperature', 'Not recorded'))}
              {vrow("BMI", vitals.get('bmi', 'Not recorded'))}
              {f'<div class="summary">{summary_html}</div>' if summary_html else ''}
            </div>
            """)
            st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
            d1, d2 = st.columns(2)
            with open(chosen_path, "rb") as f:
                d1.download_button("Download JSON", f.read(), file_name=chosen_path.name,
                                   mime="application/json", use_container_width=True, key="browse_dl_json")
            csv_path = OUTPUT_DIR / chosen_path.name.replace(".json", ".csv")
            if csv_path.exists():
                with open(csv_path, "rb") as f:
                    d2.download_button("Download CSV", f.read(), file_name=csv_path.name,
                                       mime="text/csv", use_container_width=True, key="browse_dl_csv")
        with c_right:
            html(chat_html(conv.get("turns", [])))

# ══════════════════════════════════════════════════════════════════════════════
# TAB: THE NUMBERS
# ══════════════════════════════════════════════════════════════════════════════
with tab_analytics:
    if not all_convs:
        html('<div class="notice"><p><strong>No numbers yet.</strong> Make a batch and the charts fill in here.</p></div>')
    else:
        rows = []
        for _, d in batches:
            for c in d.get("conversations", []):
                m = c.get("metadata", {})
                rows.append({
                    "Batch": d.get("batch_id", ""),
                    "Patient": m.get("patient_name", ""),
                    "Condition": m.get("condition", ""),
                    "Language": m.get("language", "English"),
                    "Age": m.get("age", 0),
                    "Gender": m.get("gender", ""),
                    "Visit type": m.get("visit_type", ""),
                    "Lines": c.get("turn_count", 0),
                    "Doctor": m.get("doctor", ""),
                    "Check": {"pass": "Passed", "flag": "Flagged"}.get(c.get("quality_score"), "Not checked"),
                })
        df = pd.DataFrame(rows)
        checked = df[df["Check"] != "Not checked"]
        passed = (checked["Check"] == "Passed").sum()
        women = (df["Gender"] == "Female").sum()
        men = (df["Gender"] == "Male").sum()

        html(f"""
        <p class="h2">The numbers</p>
        <p class="sub">Everything below is counted from the {len(df)} visits in this demo.</p>
        <div class="kpis">
          <div class="kpi rise"><div class="num">{len(df)}</div><div class="lbl">doctor visits</div></div>
          <div class="kpi rise" style="--d:60ms"><div class="num">{passed}<small> / {len(checked)}</small></div><div class="lbl">passed the quality check</div></div>
          <div class="kpi rise" style="--d:120ms"><div class="num">{df['Lines'].mean():.1f}</div><div class="lbl">lines of talk per visit</div></div>
          <div class="kpi rise" style="--d:180ms"><div class="num">{df['Age'].min()}<small> to </small>{df['Age'].max()}</div><div class="lbl">patient ages</div></div>
        </div>
        """)

        a1, a2 = st.columns([1.15, 1], gap="medium")
        with a1:
            html(f'<div class="panel"><h5>Health conditions</h5>{bars_html(df["Condition"].value_counts(), limit=10)}</div>')
            turn_counts = df["Lines"].value_counts().sort_index()
            top = turn_counts.max()
            cols = "".join(
                f'<div class="col"><span class="c">{cnt}</span>'
                f'<div class="b" style="height:{cnt / top * 78:.0f}%;animation-delay:{i * 50}ms"></div>'
                f'<span class="x">{lines}</span></div>'
                for i, (lines, cnt) in enumerate(turn_counts.items())
            )
            html(f'<div class="panel"><h5>How long each visit runs</h5><div class="histo">{cols}</div>'
                 f'<p class="label" style="text-align:center;margin:0.8rem 0 0">lines of talk per visit</p></div>')
        with a2:
            html(f'<div class="panel"><h5>Kinds of visits</h5>{bars_html(df["Visit type"].value_counts(), dim=True)}</div>')
            ages = pd.cut(df["Age"], bins=[0, 29, 44, 64, 200], labels=["Under 30", "30 to 44", "45 to 64", "65 and up"])
            html(f'<div class="panel"><h5>Age groups</h5>{bars_html(ages.value_counts().reindex(ages.cat.categories), dim=True)}</div>')
            langs = df["Language"].value_counts()
            lang_rows = "".join(
                f'<div class="legend" style="margin-bottom:6px"><span>{escape(l)}</span><b>{n}</b></div>' for l, n in langs.items()
            )
            html(f"""
            <div class="panel"><h5>Patients</h5>
              <div class="legend"><span>Women <b>{women}</b></span><span>Men <b>{men}</b></span></div>
              <div class="split-bar"><span style="flex:{women}"></span><span style="flex:{men}"></span></div>
              <p class="label" style="margin-top:1.1rem">Languages</p>{lang_rows}
            </div>
            """)

        html('<p class="h2" style="margin-top:1rem">Every visit</p><p class="sub">The full list. Click a column to sort.</p>')
        st.dataframe(
            df[["Patient", "Condition", "Visit type", "Language", "Age", "Gender", "Lines", "Doctor", "Check"]],
            use_container_width=True, hide_index=True, height=420,
        )

# ══════════════════════════════════════════════════════════════════════════════
# TAB: MAKE NEW VISITS
# ══════════════════════════════════════════════════════════════════════════════
with tab_gen:
    if DEMO:
        html("""
        <div class="notice"><p><strong>This part is turned off in the public demo.</strong>
        Making new visits uses a paid AI account, so it only runs on my own machine.
        Below is everything you'd set for a batch.</p></div>
        """)

    col_cfg, col_log = st.columns([1, 1], gap="large")

    with col_cfg:
        html('<p class="h2" style="font-size:18px">Batch settings</p>')

        tab_condition_options = ["Random (all conditions)"] + sorted(CONDITIONS)
        tab_condition = st.selectbox("Health condition", tab_condition_options, key="tab_condition", disabled=DEMO)
        condition = None if tab_condition == "Random (all conditions)" else tab_condition

        tab_language = st.selectbox("Language", LANGUAGES, key="tab_language", disabled=DEMO)

        n = st.number_input(
            "How many visits", min_value=1, max_value=1000, value=50, step=1, disabled=DEMO,
            help="Number of doctor-patient conversations to generate in this batch (1 to 1000)",
        )
        tab_workers = st.slider("Run at the same time", min_value=1, max_value=10, value=3, key="tab_workers", disabled=DEMO)

        html('<p class="h2" style="font-size:18px;margin-top:1.4rem">Who it\'s for</p>')
        spec_client = st.text_input("Client name", placeholder="e.g. Jordan Reyes", key="spec_client", disabled=DEMO)
        spec_org = st.text_input("Organization", placeholder="e.g. your company", key="spec_org", disabled=DEMO)
        spec_use_case = st.selectbox(
            "What it's for",
            ["AI Model Training", "Benchmarking", "Research", "Software Testing", "Other"],
            key="spec_use_case", disabled=DEMO,
        )
        spec_turn_length = st.selectbox(
            "Visit length",
            ["Standard (12–16 turns)", "Short (8–12 turns)", "Long (16–20 turns)"],
            key="spec_turn_length", disabled=DEMO,
        )
        _turn_range_map = {
            "Short (8–12 turns)": "8–12",
            "Standard (12–16 turns)": "12–16",
            "Long (16–20 turns)": "16–20",
        }

        age_col1, age_col2 = st.columns(2)
        spec_age_min = age_col1.number_input("Youngest patient", min_value=0, max_value=120, value=18, step=1, key="spec_age_min", disabled=DEMO)
        spec_age_max = age_col2.number_input("Oldest patient", min_value=0, max_value=120, value=80, step=1, key="spec_age_max", disabled=DEMO)

        spec_gender_mix = st.selectbox("Patients", ["Mixed", "Male Only", "Female Only"], key="spec_gender_mix", disabled=DEMO)
        spec_instructions = st.text_area(
            "Anything else (optional)",
            placeholder="e.g. Focus on follow-ups after surgery, have every patient worry about cost",
            height=90, key="spec_instructions", disabled=DEMO,
        )

        spec = {
            "client_name": spec_client,
            "organization": spec_org,
            "use_case": spec_use_case,
            "turn_length_label": spec_turn_length,
            "turn_range": _turn_range_map[spec_turn_length],
            "age_min": int(spec_age_min),
            "age_max": int(spec_age_max),
            "gender_mix": spec_gender_mix,
            "special_instructions": spec_instructions,
        }

        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
        run_clicked = st.button("Make the batch", use_container_width=True, disabled=DEMO)

    with col_log:
        html('<p class="h2" style="font-size:18px">Live log</p>')
        log_placeholder = st.empty()
        idle = "Turned off in the demo." if DEMO else "Waiting for a batch to start."
        log_placeholder.markdown(f'<div class="log">{idle}</div>', unsafe_allow_html=True)
        progress_placeholder = st.empty()

    # ── Run logic ───────────────────────────────────────────────────────────
    if run_clicked and not DEMO:
        log_lines = []

        def _render_log(lines):
            html_lines = []
            for ln in lines[-30:]:
                safe = escape(ln)
                if "✓" in ln or "complete" in ln.lower() or "done" in ln.lower():
                    html_lines.append(f'<span class="ok">{safe}</span>')
                elif "error" in ln.lower() or "✗" in ln or "fail" in ln.lower():
                    html_lines.append(f'<span class="err">{safe}</span>')
                else:
                    html_lines.append(f'<span class="info">{safe}</span>')
            body = "\n".join(html_lines) if html_lines else "Starting…"
            log_placeholder.markdown(f'<div class="log">{body}</div>', unsafe_allow_html=True)

        def progress_callback(done, total, message):
            pct = int((done / total) * 100)
            progress_placeholder.progress(pct)
            log_lines.append(message)
            _render_log(log_lines)

        log_lines.append(f"Starting batch: {n} conversations | {tab_language} | {tab_condition}")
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
        load_all_batches.clear()

        progress_placeholder.progress(100)
        log_lines.append(f"✓ Batch {result['batch_id']} complete: {result['generated']} generated, {result['errors']} errors")
        _render_log(log_lines)

        st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

        rm1, rm2, rm3, rm4, rm5, rm6 = st.columns(6)
        rm1.metric("Generated", result["generated"])
        rm2.metric("Passed", result.get("passed", result["generated"]))
        rm3.metric("Flagged", result.get("flagged", 0))
        rm4.metric("Errors", result["errors"])
        rm5.metric("Elapsed", f"{result['elapsed_seconds']}s")
        rm6.metric("Avg per visit", f"{result['avg_seconds_per_conversation']}s")

        st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)

        dl1, dl2 = st.columns(2)
        with open(result["json_path"], "rb") as f:
            dl1.download_button("Download JSON", f, file_name=Path(result["json_path"]).name,
                                mime="application/json", use_container_width=True, key="dl_json_gen")
        with open(result["csv_path"], "rb") as f:
            dl2.download_button("Download CSV", f, file_name=Path(result["csv_path"]).name,
                                mime="text/csv", use_container_width=True, key="dl_csv_gen")

        if result.get("flag_log"):
            with st.expander(f"Quality flags ({len(result['flag_log'])} conversations)"):
                st.json(result["flag_log"])

        if result["error_log"]:
            with st.expander(f"Error log ({len(result['error_log'])} errors)"):
                st.json(result["error_log"])

# ── Footer ─────────────────────────────────────────────────────────────────────
html(f"""
<footer class="foot">
  <span>Built by Drevon Bullock · 2026</span>
  <a href="{GITHUB_URL}" target="_blank" rel="noopener">Source on GitHub ↗</a>
</footer>
""")
