"""
app.py — StudyMind AI: Premium Study Assistant Frontend
"""

import uuid, json, re, time
import requests
import streamlit as st

API_URL = "http://localhost:8000"

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="StudyMind AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=Inter:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Global reset & base ── */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, .stApp {
    background: #0A0F1E !important;
    color: #E2E8F0 !important;
    font-family: 'Inter', sans-serif !important;
}

/* hide streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0D1321 0%, #111827 100%) !important;
    border-right: 1px solid rgba(124,58,237,0.25) !important;
}
[data-testid="stSidebar"] > div:first-child { padding-top: 0 !important; }

/* ── Sidebar brand header ── */
.brand-header {
    background: linear-gradient(135deg, #7C3AED 0%, #06B6D4 100%);
    padding: 24px 20px;
    margin: -1rem -1rem 1.5rem -1rem;
    text-align: center;
}
.brand-logo { font-size: 2.5rem; margin-bottom: 4px; }
.brand-name {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.4rem;
    font-weight: 700;
    color: white;
    letter-spacing: -0.5px;
}
.brand-tagline { font-size: 0.7rem; color: rgba(255,255,255,0.75); letter-spacing: 2px; text-transform: uppercase; }

/* ── Sidebar sections ── */
.sidebar-section {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(124,58,237,0.2);
    border-radius: 12px;
    padding: 14px;
    margin-bottom: 12px;
}
.sidebar-section-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.7rem;
    font-weight: 600;
    color: #7C3AED;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 10px;
}

/* ── File list items ── */
.doc-item {
    background: rgba(124,58,237,0.1);
    border: 1px solid rgba(124,58,237,0.25);
    border-radius: 8px;
    padding: 8px 12px;
    margin: 5px 0;
    font-size: 0.8rem;
    color: #C4B5FD;
    display: flex;
    align-items: center;
    gap: 8px;
    font-family: 'JetBrains Mono', monospace;
}

/* ── Main content area ── */
.main-content {
    padding: 0 !important;
}

/* ── Hero section ── */
.hero {
    background: linear-gradient(135deg, #0D1321 0%, #1a0533 50%, #0A0F1E 100%);
    border-bottom: 1px solid rgba(124,58,237,0.2);
    padding: 32px 40px;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -10%;
    width: 400px;
    height: 400px;
    background: radial-gradient(circle, rgba(124,58,237,0.15) 0%, transparent 70%);
    border-radius: 50%;
    pointer-events: none;
}
.hero::after {
    content: '';
    position: absolute;
    bottom: -30%;
    left: 20%;
    width: 300px;
    height: 300px;
    background: radial-gradient(circle, rgba(6,182,212,0.1) 0%, transparent 70%);
    border-radius: 50%;
    pointer-events: none;
}
.hero-eyebrow {
    font-size: 0.7rem;
    font-weight: 600;
    color: #06B6D4;
    letter-spacing: 3px;
    text-transform: uppercase;
    margin-bottom: 8px;
}
.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.2rem;
    font-weight: 700;
    color: #F8FAFC;
    letter-spacing: -1px;
    line-height: 1.2;
    margin-bottom: 8px;
}
.hero-title span {
    background: linear-gradient(135deg, #7C3AED, #06B6D4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.hero-sub {
    color: #94A3B8;
    font-size: 0.95rem;
    max-width: 500px;
}
.hero-stats {
    display: flex;
    gap: 24px;
    margin-top: 20px;
}
.stat-pill {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 20px;
    padding: 6px 14px;
    font-size: 0.78rem;
    color: #CBD5E1;
    display: flex;
    align-items: center;
    gap: 6px;
}
.stat-pill .dot {
    width: 6px;
    height: 6px;
    background: #10B981;
    border-radius: 50%;
    box-shadow: 0 0 6px #10B981;
    display: inline-block;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(255,255,255,0.03) !important;
    border-bottom: 1px solid rgba(124,58,237,0.2) !important;
    padding: 0 32px !important;
    gap: 0 !important;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    color: #64748B !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    padding: 14px 20px !important;
    border-bottom: 2px solid transparent !important;
    border-radius: 0 !important;
    transition: all 0.2s !important;
}
.stTabs [aria-selected="true"] {
    background: transparent !important;
    color: #A78BFA !important;
    border-bottom: 2px solid #7C3AED !important;
}
.stTabs [data-baseweb="tab-panel"] {
    padding: 24px 32px !important;
}

/* ── Chat bubbles ── */
.chat-container { display: flex; flex-direction: column; gap: 16px; }

.chat-bubble-user {
    background: linear-gradient(135deg, #7C3AED, #6D28D9);
    color: white;
    padding: 14px 18px;
    border-radius: 18px 18px 4px 18px;
    max-width: 75%;
    align-self: flex-end;
    font-size: 0.9rem;
    line-height: 1.6;
    box-shadow: 0 4px 20px rgba(124,58,237,0.3);
}
.chat-bubble-ai {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(124,58,237,0.2);
    color: #E2E8F0;
    padding: 14px 18px;
    border-radius: 18px 18px 18px 4px;
    max-width: 80%;
    align-self: flex-start;
    font-size: 0.9rem;
    line-height: 1.7;
    backdrop-filter: blur(10px);
}
.chat-role-label {
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 1px;
    text-transform: uppercase;
    margin-bottom: 6px;
    opacity: 0.6;
}

/* ── Source cards ── */
.source-card {
    background: rgba(6,182,212,0.06);
    border: 1px solid rgba(6,182,212,0.2);
    border-left: 3px solid #06B6D4;
    border-radius: 8px;
    padding: 10px 14px;
    margin: 6px 0;
    font-size: 0.8rem;
}
.source-card .src-file { color: #67E8F9; font-family: 'JetBrains Mono', monospace; font-weight: 500; }
.source-card .src-page { color: #94A3B8; margin: 2px 0; }
.source-card .src-excerpt { color: #CBD5E1; font-style: italic; font-size: 0.75rem; margin-top: 6px; border-top: 1px solid rgba(6,182,212,0.15); padding-top: 6px; }

/* ── Feature cards ── */
.feature-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(124,58,237,0.2);
    border-radius: 16px;
    padding: 20px;
    transition: all 0.2s;
    height: 100%;
}
.feature-card:hover { border-color: rgba(124,58,237,0.5); background: rgba(124,58,237,0.08); }
.feature-icon { font-size: 1.8rem; margin-bottom: 10px; }
.feature-title {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 600;
    font-size: 1rem;
    color: #F1F5F9;
    margin-bottom: 6px;
}
.feature-desc { font-size: 0.82rem; color: #94A3B8; line-height: 1.5; }

/* ── Quiz cards ── */
.quiz-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(124,58,237,0.2);
    border-radius: 14px;
    padding: 20px;
    margin-bottom: 16px;
}
.quiz-q {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1rem;
    font-weight: 600;
    color: #F1F5F9;
    margin-bottom: 14px;
    line-height: 1.5;
}
.quiz-option {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 8px;
    padding: 10px 14px;
    margin: 6px 0;
    font-size: 0.88rem;
    color: #CBD5E1;
    cursor: pointer;
    transition: all 0.15s;
}
.quiz-option-correct { border-color: #10B981 !important; background: rgba(16,185,129,0.1) !important; color: #6EE7B7 !important; }
.quiz-option-wrong { border-color: #EF4444 !important; background: rgba(239,68,68,0.1) !important; color: #FCA5A5 !important; }
.quiz-answer-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(16,185,129,0.15);
    border: 1px solid rgba(16,185,129,0.3);
    color: #6EE7B7;
    border-radius: 20px;
    padding: 4px 12px;
    font-size: 0.78rem;
    font-weight: 600;
    margin-top: 10px;
}
.quiz-explanation {
    background: rgba(6,182,212,0.07);
    border-left: 3px solid #06B6D4;
    border-radius: 0 8px 8px 0;
    padding: 10px 14px;
    margin-top: 10px;
    font-size: 0.82rem;
    color: #94A3B8;
    line-height: 1.6;
}

/* ── Summary output ── */
.summary-box {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(124,58,237,0.2);
    border-radius: 14px;
    padding: 24px;
    line-height: 1.8;
    color: #CBD5E1;
    font-size: 0.9rem;
}
.summary-box h1,h2,h3 { font-family: 'Space Grotesk', sans-serif; color: #F1F5F9; margin: 16px 0 8px; }

/* ── Study plan ── */
.plan-day {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(124,58,237,0.15);
    border-left: 4px solid #7C3AED;
    border-radius: 0 12px 12px 0;
    padding: 16px 20px;
    margin-bottom: 10px;
}
.plan-day-label {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.7rem;
    font-weight: 600;
    color: #7C3AED;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 6px;
}

/* ── Buttons override ── */
.stButton > button {
    background: linear-gradient(135deg, #7C3AED, #6D28D9) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 500 !important;
    font-size: 0.88rem !important;
    padding: 8px 18px !important;
    transition: all 0.2s !important;
    box-shadow: 0 2px 12px rgba(124,58,237,0.3) !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(124,58,237,0.4) !important;
}
.stButton > button[kind="secondary"] {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    box-shadow: none !important;
}

/* ── Inputs ── */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(124,58,237,0.3) !important;
    border-radius: 10px !important;
    color: #E2E8F0 !important;
    font-family: 'Inter', sans-serif !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #7C3AED !important;
    box-shadow: 0 0 0 2px rgba(124,58,237,0.2) !important;
}
.stChatInput > div {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(124,58,237,0.3) !important;
    border-radius: 14px !important;
}

/* ── Sliders & selects ── */
.stSlider > div { color: #94A3B8 !important; }
.stSelectbox label, .stSlider label, .stTextInput label, .stTextArea label,
.stRadio label, .stNumberInput label, .stFileUploader label {
    color: #94A3B8 !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
}

/* ── Spinner ── */
.stSpinner > div { border-top-color: #7C3AED !important; }

/* ── Alerts ── */
.stSuccess { background: rgba(16,185,129,0.1) !important; border-color: #10B981 !important; color: #6EE7B7 !important; }
.stError { background: rgba(239,68,68,0.1) !important; border-color: #EF4444 !important; color: #FCA5A5 !important; }
.stInfo { background: rgba(6,182,212,0.1) !important; border-color: #06B6D4 !important; color: #67E8F9 !important; }
.stWarning { background: rgba(245,158,11,0.1) !important; border-color: #F59E0B !important; color: #FCD34D !important; }

/* ── Expander ── */
.streamlit-expanderHeader {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(124,58,237,0.2) !important;
    border-radius: 10px !important;
    color: #94A3B8 !important;
    font-size: 0.82rem !important;
}

/* ── Score badge ── */
.score-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.6rem;
    font-weight: 700;
    padding: 12px 24px;
    border-radius: 14px;
    margin: 16px 0;
}
.score-great { background: rgba(16,185,129,0.15); color: #6EE7B7; border: 1px solid #10B981; }
.score-ok { background: rgba(245,158,11,0.15); color: #FCD34D; border: 1px solid #F59E0B; }
.score-low { background: rgba(239,68,68,0.15); color: #FCA5A5; border: 1px solid #EF4444; }

/* ── Flashcard ── */
.flashcard {
    background: linear-gradient(135deg, rgba(124,58,237,0.1), rgba(6,182,212,0.05));
    border: 1px solid rgba(124,58,237,0.3);
    border-radius: 16px;
    padding: 24px;
    margin: 10px 0;
    text-align: center;
    min-height: 120px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}
.flashcard-q { font-family: 'Space Grotesk', sans-serif; font-size: 1.05rem; font-weight: 600; color: #F1F5F9; margin-bottom: 10px; }
.flashcard-a { color: #A78BFA; font-size: 0.9rem; line-height: 1.6; }
.flashcard-divider { width: 40px; height: 2px; background: linear-gradient(90deg,#7C3AED,#06B6D4); margin: 10px auto; border-radius: 2px; }

/* ── Progress bar ── */
.stProgress > div > div > div { background: linear-gradient(90deg, #7C3AED, #06B6D4) !important; border-radius: 4px !important; }

/* ── Upload zone ── */
[data-testid="stFileUploader"] {
    background: rgba(124,58,237,0.05) !important;
    border: 2px dashed rgba(124,58,237,0.3) !important;
    border-radius: 12px !important;
}

/* ── Divider ── */
.fancy-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(124,58,237,0.4), rgba(6,182,212,0.4), transparent);
    margin: 20px 0;
    border: none;
}

/* ── Metric cards ── */
.metric-row { display: flex; gap: 12px; flex-wrap: wrap; margin: 12px 0; }
.metric-card {
    flex: 1;
    min-width: 100px;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(124,58,237,0.2);
    border-radius: 12px;
    padding: 14px 16px;
    text-align: center;
}
.metric-val { font-family: 'Space Grotesk', sans-serif; font-size: 1.6rem; font-weight: 700; color: #A78BFA; }
.metric-lbl { font-size: 0.7rem; color: #64748B; text-transform: uppercase; letter-spacing: 1px; margin-top: 2px; }

/* dark scrollbar */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #0A0F1E; }
::-webkit-scrollbar-thumb { background: rgba(124,58,237,0.4); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(124,58,237,0.7); }
</style>
""", unsafe_allow_html=True)


# ── Session state ──────────────────────────────────────────────────────────
def init_state():
    # Each new visitor/tab gets a unique session_id stored in URL
    # Same tab refresh చేసినా same session maintain అవుతుంది
    # Different visitor కి different URL param → fresh session
    params = st.query_params
    if "sid" not in params:
        sid = str(uuid.uuid4())
        st.query_params["sid"] = sid
    else:
        sid = params["sid"]

    defaults = {
        "session_id": sid,
        "messages": [],
        "sources_list": [],
        "quiz_data": None,
        "quiz_answers": {},
        "quiz_submitted": False,
        "summary_result": None,
        "plan_result": None,
        "active_flashcards": [],
        "fc_index": 0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

# ── Helper: API call ──────────────────────────────────────────────────────────
def api_post(endpoint, payload=None, files=None):
    try:
        if files:
            r = requests.post(f"{API_URL}{endpoint}", files=files, timeout=120)
        else:
            r = requests.post(f"{API_URL}{endpoint}", json=payload, timeout=120)
        return r
    except requests.exceptions.ConnectionError:
        return None

def api_get(endpoint):
    try:
        return requests.get(f"{API_URL}{endpoint}", timeout=10)
    except:
        return None

def check_backend():
    r = api_get("/health")
    return r is not None and r.status_code == 200

# ── Parse quiz text ──────────────────────────────────────────────────────────
def parse_quiz(raw):
    questions = []
    blocks = re.split(r'(?=Q\d+:)', raw.strip())
    for block in blocks:
        block = block.strip()
        if not block or not re.match(r'Q\d+:', block):
            continue
        lines = block.split('\n')
        q_text = re.sub(r'^Q\d+:\s*', '', lines[0]).strip()
        options, answer, explanation = {}, '', ''
        for line in lines[1:]:
            m = re.match(r'^([A-D])\)\s*(.*)', line.strip())
            if m:
                options[m.group(1)] = m.group(2).strip()
            elif line.startswith('ANSWER:'):
                answer = line.replace('ANSWER:', '').strip().upper()
            elif line.startswith('EXPLANATION:'):
                explanation = line.replace('EXPLANATION:', '').strip()
        if q_text and options and answer:
            questions.append({'q': q_text, 'options': options, 'answer': answer, 'explanation': explanation})
    return questions

# ── Parse flashcards ──────────────────────────────────────────────────────────
def parse_flashcards(text):
    cards = []
    for line in text.split('\n'):
        line = line.strip()
        if line.startswith('Q:'):
            cards.append({'q': line[2:].strip(), 'a': ''})
        elif line.startswith('A:') and cards:
            cards[-1]['a'] = line[2:].strip()
    return [c for c in cards if c['q'] and c['a']]


# ╔══════════════════════════════════════════════════════════════════╗
# ║  SIDEBAR                                                         ║
# ╚══════════════════════════════════════════════════════════════════╝
with st.sidebar:
    st.markdown("""
    <div class="brand-header">
        <div class="brand-logo">🧠</div>
        <div class="brand-name">StudyMind AI</div>
        <div class="brand-tagline">Powered by Groq + LLaMA 3</div>
    </div>
    """, unsafe_allow_html=True)

    # Backend status
    backend_ok = check_backend()
    if backend_ok:
        st.markdown('<p style="font-size:0.75rem;color:#10B981;text-align:center;margin-bottom:12px;">● Backend connected</p>', unsafe_allow_html=True)
    else:
        st.markdown('<p style="font-size:0.75rem;color:#EF4444;text-align:center;margin-bottom:12px;">● Backend offline — start uvicorn</p>', unsafe_allow_html=True)

    # Upload section
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-section-title">📄 Upload Documents</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader("PDF only, up to 200MB", type=["pdf"], label_visibility="collapsed")
    if uploaded_file:
        if st.button("⚡ Ingest Document", use_container_width=True):
            with st.spinner("Processing PDF…"):
                r = api_post("/upload", files={"file": (uploaded_file.name, uploaded_file, "application/pdf")})
            if r and r.status_code == 200:
                data = r.json()
                st.success(f"✅ {data['chunk_count']} chunks indexed")
                # refresh sources
                rs = api_get("/sources")
                if rs and rs.status_code == 200:
                    st.session_state.sources_list = rs.json()["sources"]
            elif r:
                st.error(r.json().get("detail", "Upload failed"))
            else:
                st.error("Backend unreachable")
    st.markdown('</div>', unsafe_allow_html=True)

    # Knowledge base
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-section-title">📚 Knowledge Base</div>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        if st.button("↻ Refresh", use_container_width=True):
            rs = api_get("/sources")
            if rs and rs.status_code == 200:
                st.session_state.sources_list = rs.json()["sources"]
    with col2:
        if st.button("🗑 Clear Chat", use_container_width=True):
            requests.delete(f"{API_URL}/session/{st.session_state.session_id}")
            st.session_state.messages = []
            st.session_state.session_id = str(uuid.uuid4())
            st.rerun()

    if st.session_state.sources_list:
        for src in st.session_state.sources_list:
            st.markdown(f'<div class="doc-item">📄 {src}</div>', unsafe_allow_html=True)
        st.markdown(f'<p style="font-size:0.7rem;color:#64748B;margin-top:8px;">{len(st.session_state.sources_list)} document(s) in knowledge base</p>', unsafe_allow_html=True)
    else:
        st.markdown('<p style="font-size:0.8rem;color:#475569;text-align:center;padding:10px;">No documents yet.<br>Upload a PDF to begin.</p>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Quick stats
    if st.session_state.messages:
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.markdown('<div class="sidebar-section-title">📊 Session Stats</div>', unsafe_allow_html=True)
        user_msgs = sum(1 for m in st.session_state.messages if m["role"] == "user")
        st.markdown(f"""
        <div class="metric-row">
            <div class="metric-card"><div class="metric-val">{user_msgs}</div><div class="metric-lbl">Questions</div></div>
            <div class="metric-card"><div class="metric-val">{len(st.session_state.sources_list)}</div><div class="metric-lbl">Docs</div></div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f'<p style="font-size:0.65rem;color:#334155;text-align:center;margin-top:12px;">Session {st.session_state.session_id[:8]}…</p>', unsafe_allow_html=True)


# ╔══════════════════════════════════════════════════════════════════╗
# ║  HERO                                                            ║
# ╚══════════════════════════════════════════════════════════════════╝
st.markdown("""
<div class="hero">
    <div class="hero-eyebrow">AI-Powered Learning Platform</div>
    <div class="hero-title">Your documents.<br><span>Infinite understanding.</span></div>
    <div class="hero-sub">Upload study materials and unlock AI-powered tutoring, quizzes, summaries, and personalized study plans — all grounded in your own content.</div>
    <div class="hero-stats">
        <div class="stat-pill"><span class="dot"></span> LLaMA 3.3 70B via Groq</div>
        <div class="stat-pill"><span class="dot"></span> Local Embeddings</div>
        <div class="stat-pill"><span class="dot"></span> ChromaDB Vector Store</div>
    </div>
</div>
""", unsafe_allow_html=True)


# ╔══════════════════════════════════════════════════════════════════╗
# ║  MAIN TABS                                                       ║
# ╚══════════════════════════════════════════════════════════════════╝
tab_chat, tab_summary, tab_quiz, tab_plan, tab_docs = st.tabs([
    "💬  AI Tutor",
    "📝  Smart Summary",
    "❓  Quiz Me",
    "📅  Study Planner",
    "📁  Documents",
])


# ──────────────────────────────────────────────────────────────────
# TAB 1: AI TUTOR CHAT
# ──────────────────────────────────────────────────────────────────
with tab_chat:
    if not st.session_state.sources_list:
        # Empty state
        st.markdown("""
        <div style="text-align:center;padding:60px 20px;">
            <div style="font-size:4rem;margin-bottom:16px;">📄</div>
            <div style="font-family:'Space Grotesk',sans-serif;font-size:1.3rem;font-weight:600;color:#F1F5F9;margin-bottom:8px;">Upload a PDF to start chatting</div>
            <div style="color:#64748B;font-size:0.9rem;max-width:400px;margin:0 auto;">Use the sidebar to upload your study material. Once ingested, ask anything and get grounded, cited answers.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Render chat history
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                st.markdown(f"""
                <div style="display:flex;justify-content:flex-end;margin:12px 0;">
                    <div>
                        <div class="chat-role-label" style="text-align:right;color:#A78BFA;">You</div>
                        <div class="chat-bubble-user">{msg["content"]}</div>
                    </div>
                    <div style="width:32px;height:32px;border-radius:50%;background:linear-gradient(135deg,#7C3AED,#6D28D9);display:flex;align-items:center;justify-content:center;margin-left:10px;flex-shrink:0;font-size:0.9rem;">👤</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div style="display:flex;justify-content:flex-start;margin:12px 0;">
                    <div style="width:32px;height:32px;border-radius:50%;background:linear-gradient(135deg,#06B6D4,#0891B2);display:flex;align-items:center;justify-content:center;margin-right:10px;flex-shrink:0;font-size:0.9rem;">🧠</div>
                    <div style="max-width:80%;">
                        <div class="chat-role-label" style="color:#67E8F9;">StudyMind AI</div>
                        <div class="chat-bubble-ai">{msg["content"]}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                if msg.get("sources"):
                    with st.expander(f"📎 {len(msg['sources'])} source(s) cited"):
                        for src in msg["sources"]:
                            st.markdown(f"""
                            <div class="source-card">
                                <div class="src-file">📄 {src['source']}</div>
                                <div class="src-page">Page {src['page']}</div>
                                <div class="src-excerpt">{src['excerpt']}</div>
                            </div>
                            """, unsafe_allow_html=True)

        # Suggested questions
        if len(st.session_state.messages) == 0:
            st.markdown('<div style="margin:20px 0 12px;font-size:0.78rem;color:#64748B;font-weight:500;text-transform:uppercase;letter-spacing:1px;">Try asking…</div>', unsafe_allow_html=True)
            suggestions = [
                "Summarize the key concepts in this document",
                "What are the most important topics I should study?",
                "Explain the main ideas in simple terms",
                "What questions might appear on an exam about this?",
            ]
            cols = st.columns(2)
            for i, sug in enumerate(suggestions):
                with cols[i % 2]:
                    if st.button(sug, key=f"sug_{i}", use_container_width=True):
                        st.session_state._pending_question = sug
                        st.rerun()

    # Chat input
    question = st.chat_input("Ask anything about your documents…")
    
    # Handle suggested question clicks
    if hasattr(st.session_state, '_pending_question'):
        question = st.session_state._pending_question
        del st.session_state._pending_question

    if question:
        if not st.session_state.sources_list:
            st.warning("Please upload a PDF first using the sidebar.")
        else:
            st.session_state.messages.append({"role": "user", "content": question})
            with st.spinner("Thinking…"):
                r = api_post("/ask", {"question": question, "session_id": st.session_state.session_id})
            if r and r.status_code == 200:
                data = r.json()
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": data["answer"],
                    "sources": data["sources"],
                })
            elif r:
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"⚠️ Error: {r.json().get('detail','Unknown error')}",
                    "sources": [],
                })
            else:
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": "⚠️ Cannot reach backend. Make sure uvicorn is running.",
                    "sources": [],
                })
            st.rerun()


# ──────────────────────────────────────────────────────────────────
# TAB 2: SMART SUMMARY
# ──────────────────────────────────────────────────────────────────
with tab_summary:
    st.markdown('<div style="font-family:\'Space Grotesk\',sans-serif;font-size:1.3rem;font-weight:700;color:#F1F5F9;margin-bottom:4px;">📝 Smart Summary Generator</div>', unsafe_allow_html=True)
    st.markdown('<div style="color:#64748B;font-size:0.87rem;margin-bottom:24px;">Generate AI-powered summaries of your documents in multiple formats.</div>', unsafe_allow_html=True)

    if not st.session_state.sources_list:
        st.info("Upload a PDF first to generate summaries.")
    else:
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            sel_doc = st.selectbox("Select document", st.session_state.sources_list, key="sum_doc")
        with col2:
            sum_style = st.selectbox("Summary style", ["comprehensive", "bullet", "flashcard"], key="sum_style",
                                     format_func=lambda x: {"comprehensive":"📖 Comprehensive","bullet":"• Bullet Points","flashcard":"🎴 Flashcards"}[x])
        with col3:
            st.markdown("<br>", unsafe_allow_html=True)
            gen_sum = st.button("✨ Generate", use_container_width=True, key="gen_sum_btn")

        if gen_sum:
            with st.spinner(f"Generating {sum_style} summary…"):
                r = api_post("/summarize", {"filename": sel_doc, "style": sum_style})
            if r and r.status_code == 200:
                st.session_state.summary_result = r.json()
            elif r:
                st.error(r.json().get("detail", "Summary failed"))
            else:
                st.error("Backend unreachable")

        if st.session_state.summary_result:
            res = st.session_state.summary_result
            st.markdown('<hr class="fancy-divider">', unsafe_allow_html=True)

            col_a, col_b = st.columns([4, 1])
            with col_a:
                st.markdown(f'<div style="font-size:0.78rem;color:#64748B;margin-bottom:12px;">📄 {res["filename"]} · Style: {res["style"]}</div>', unsafe_allow_html=True)
            with col_b:
                if st.button("📋 Copy", key="copy_sum"):
                    st.toast("Copied to clipboard! (use Ctrl+A, Ctrl+C on the text below)")

            if res["style"] == "flashcard":
                cards = parse_flashcards(res["summary"])
                if cards:
                    st.markdown(f'<div style="font-size:0.85rem;color:#94A3B8;margin-bottom:16px;">🎴 {len(cards)} flashcards generated</div>', unsafe_allow_html=True)
                    # Flashcard navigator
                    if "fc_idx" not in st.session_state:
                        st.session_state.fc_idx = 0
                    if st.session_state.fc_idx >= len(cards):
                        st.session_state.fc_idx = 0
                    card = cards[st.session_state.fc_idx]
                    st.markdown(f"""
                    <div class="flashcard">
                        <div class="flashcard-q">Q: {card['q']}</div>
                        <div class="flashcard-divider"></div>
                        <div class="flashcard-a">A: {card['a']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    nav1, nav2, nav3 = st.columns([1, 2, 1])
                    with nav1:
                        if st.button("← Prev", key="fc_prev", use_container_width=True):
                            st.session_state.fc_idx = max(0, st.session_state.fc_idx - 1)
                            st.rerun()
                    with nav2:
                        st.markdown(f'<div style="text-align:center;color:#64748B;font-size:0.8rem;padding-top:8px;">{st.session_state.fc_idx+1} / {len(cards)}</div>', unsafe_allow_html=True)
                        st.progress((st.session_state.fc_idx + 1) / len(cards))
                    with nav3:
                        if st.button("Next →", key="fc_next", use_container_width=True):
                            st.session_state.fc_idx = min(len(cards)-1, st.session_state.fc_idx + 1)
                            st.rerun()
                    st.markdown("---")
                    st.markdown("**All flashcards:**")
                    for i, c in enumerate(cards):
                        with st.expander(f"Card {i+1}: {c['q'][:60]}…"):
                            st.markdown(f"**A:** {c['a']}")
                else:
                    st.markdown(f'<div class="summary-box">{res["summary"]}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="summary-box">{res["summary"]}</div>', unsafe_allow_html=True)

            if res.get("sources"):
                with st.expander(f"📎 {len(res['sources'])} source(s)"):
                    for src in res["sources"]:
                        st.markdown(f'<div class="source-card"><div class="src-file">📄 {src["source"]}</div><div class="src-page">Page {src["page"]}</div></div>', unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────
# TAB 3: QUIZ
# ──────────────────────────────────────────────────────────────────
with tab_quiz:
    st.markdown('<div style="font-family:\'Space Grotesk\',sans-serif;font-size:1.3rem;font-weight:700;color:#F1F5F9;margin-bottom:4px;">❓ Auto Quiz Generator</div>', unsafe_allow_html=True)
    st.markdown('<div style="color:#64748B;font-size:0.87rem;margin-bottom:24px;">Test your knowledge with AI-generated multiple choice questions from your documents.</div>', unsafe_allow_html=True)

    if not st.session_state.sources_list:
        st.info("Upload a PDF first to generate quizzes.")
    else:
        qcol1, qcol2, qcol3, qcol4 = st.columns([2, 1, 1, 1])
        with qcol1:
            quiz_doc = st.selectbox("Document", st.session_state.sources_list, key="quiz_doc")
        with qcol2:
            quiz_n = st.selectbox("Questions", [3, 5, 7, 10], index=1, key="quiz_n")
        with qcol3:
            quiz_diff = st.selectbox("Difficulty", ["easy", "medium", "hard"], index=1, key="quiz_diff",
                                     format_func=lambda x: {"easy":"🟢 Easy","medium":"🟡 Medium","hard":"🔴 Hard"}[x])
        with qcol4:
            st.markdown("<br>", unsafe_allow_html=True)
            gen_quiz = st.button("🎯 Generate Quiz", use_container_width=True)

        if gen_quiz:
            st.session_state.quiz_data = None
            st.session_state.quiz_answers = {}
            st.session_state.quiz_submitted = False
            with st.spinner("Crafting questions…"):
                r = api_post("/quiz", {"filename": quiz_doc, "num_questions": quiz_n, "difficulty": quiz_diff})
            if r and r.status_code == 200:
                parsed = parse_quiz(r.json()["raw_quiz"])
                if parsed:
                    st.session_state.quiz_data = parsed
                else:
                    st.warning("Quiz generated but couldn't parse the format. Showing raw output:")
                    st.text(r.json()["raw_quiz"])
            elif r:
                st.error(r.json().get("detail", "Quiz failed"))
            else:
                st.error("Backend unreachable")

        # Render quiz
        if st.session_state.quiz_data:
            st.markdown('<hr class="fancy-divider">', unsafe_allow_html=True)
            questions = st.session_state.quiz_data
            submitted = st.session_state.quiz_submitted

            for i, q in enumerate(questions):
                st.markdown(f'<div class="quiz-card">', unsafe_allow_html=True)
                st.markdown(f'<div class="quiz-q">Q{i+1}. {q["q"]}</div>', unsafe_allow_html=True)

                options_list = [f"{k}) {v}" for k, v in q["options"].items()]
                if not submitted:
                    chosen = st.radio("", options_list, key=f"q_{i}", label_visibility="collapsed", index=None)
                    if chosen:
                        st.session_state.quiz_answers[i] = chosen[0]
                else:
                    user_ans = st.session_state.quiz_answers.get(i, "")
                    correct = q["answer"]
                    for opt_key, opt_val in q["options"].items():
                        label = f"{opt_key}) {opt_val}"
                        if opt_key == correct:
                            st.markdown(f'<div class="quiz-option quiz-option-correct">✅ {label}</div>', unsafe_allow_html=True)
                        elif opt_key == user_ans:
                            st.markdown(f'<div class="quiz-option quiz-option-wrong">❌ {label}</div>', unsafe_allow_html=True)
                        else:
                            st.markdown(f'<div class="quiz-option">{label}</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="quiz-explanation">💡 {q["explanation"]}</div>', unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)

            if not submitted:
                answered = len(st.session_state.quiz_answers)
                total = len(questions)
                st.progress(answered / total if total else 0)
                st.markdown(f'<div style="font-size:0.8rem;color:#64748B;margin-bottom:12px;">{answered}/{total} answered</div>', unsafe_allow_html=True)
                if st.button("📤 Submit Quiz", use_container_width=False, disabled=(answered < total)):
                    st.session_state.quiz_submitted = True
                    st.rerun()
                if answered < total:
                    st.caption(f"Answer all {total} questions to submit.")
            else:
                # Score
                correct_count = sum(
                    1 for i, q in enumerate(questions)
                    if st.session_state.quiz_answers.get(i, "") == q["answer"]
                )
                pct = correct_count / len(questions) * 100
                cls = "score-great" if pct >= 70 else ("score-ok" if pct >= 40 else "score-low")
                emoji = "🎉" if pct >= 70 else ("📚" if pct >= 40 else "💪")
                st.markdown(f'<div class="score-badge {cls}">{emoji} Score: {correct_count}/{len(questions)} ({pct:.0f}%)</div>', unsafe_allow_html=True)
                msg = "Excellent! You've mastered this material." if pct >= 70 else ("Good effort! Review the explanations above." if pct >= 40 else "Keep studying — check the explanations and retry.")
                st.markdown(f'<div style="color:#94A3B8;font-size:0.88rem;margin-bottom:16px;">{msg}</div>', unsafe_allow_html=True)
                if st.button("🔄 New Quiz", use_container_width=False):
                    st.session_state.quiz_data = None
                    st.session_state.quiz_answers = {}
                    st.session_state.quiz_submitted = False
                    st.rerun()


# ──────────────────────────────────────────────────────────────────
# TAB 4: STUDY PLANNER
# ──────────────────────────────────────────────────────────────────
with tab_plan:
    st.markdown('<div style="font-family:\'Space Grotesk\',sans-serif;font-size:1.3rem;font-weight:700;color:#F1F5F9;margin-bottom:4px;">📅 Personalized Study Planner</div>', unsafe_allow_html=True)
    st.markdown('<div style="color:#64748B;font-size:0.87rem;margin-bottom:24px;">Generate a day-by-day study schedule tailored to your timeline and goals.</div>', unsafe_allow_html=True)

    pcol1, pcol2 = st.columns(2)
    with pcol1:
        plan_topic = st.text_input("What are you studying?", placeholder="e.g. Machine Learning Fundamentals, Organic Chemistry, World War II…", key="plan_topic")
        plan_goal = st.text_input("Your goal", placeholder="e.g. Pass final exam, Complete certification, Master the basics", key="plan_goal", value="exam preparation")
    with pcol2:
        plan_days = st.slider("Days available", 1, 30, 7, key="plan_days")
        plan_hours = st.slider("Hours per day", 0.5, 8.0, 2.0, step=0.5, key="plan_hours")

    gen_plan = st.button("📅 Generate Study Plan", use_container_width=False, key="gen_plan_btn")

    if gen_plan:
        if not plan_topic.strip():
            st.warning("Please enter what you're studying.")
        else:
            with st.spinner("Building your personalized plan…"):
                r = api_post("/study-plan", {
                    "topic": plan_topic,
                    "days": plan_days,
                    "hours_per_day": plan_hours,
                    "goal": plan_goal,
                })
            if r and r.status_code == 200:
                st.session_state.plan_result = r.json()
            elif r:
                st.error(r.json().get("detail", "Plan generation failed"))
            else:
                st.error("Backend unreachable")

    if st.session_state.plan_result:
        res = st.session_state.plan_result
        st.markdown('<hr class="fancy-divider">', unsafe_allow_html=True)

        # Stats bar
        st.markdown(f"""
        <div class="metric-row">
            <div class="metric-card"><div class="metric-val">{res['days']}</div><div class="metric-lbl">Days</div></div>
            <div class="metric-card"><div class="metric-val">{res['hours_per_day']}</div><div class="metric-lbl">Hrs/Day</div></div>
            <div class="metric-card"><div class="metric-val">{int(res['days'] * res['hours_per_day'])}</div><div class="metric-lbl">Total Hrs</div></div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f'<div class="summary-box" style="margin-top:16px;">{res["plan"]}</div>', unsafe_allow_html=True)

        dcol1, dcol2 = st.columns(2)
        with dcol1:
            if st.button("📋 Copy Plan", key="copy_plan"):
                st.toast("Select all text below and copy manually (Ctrl+A, Ctrl+C)")
        with dcol2:
            if st.button("🔄 Regenerate", key="regen_plan"):
                st.session_state.plan_result = None
                st.rerun()


# ──────────────────────────────────────────────────────────────────
# TAB 5: DOCUMENT MANAGEMENT
# ──────────────────────────────────────────────────────────────────
with tab_docs:
    st.markdown('<div style="font-family:\'Space Grotesk\',sans-serif;font-size:1.3rem;font-weight:700;color:#F1F5F9;margin-bottom:4px;">📁 Document Management</div>', unsafe_allow_html=True)
    st.markdown('<div style="color:#64748B;font-size:0.87rem;margin-bottom:24px;">View and manage all documents in your knowledge base.</div>', unsafe_allow_html=True)

    if st.button("↻ Refresh Document List", key="refresh_docs"):
        rs = api_get("/sources")
        if rs and rs.status_code == 200:
            st.session_state.sources_list = rs.json()["sources"]
        st.rerun()

    if not st.session_state.sources_list:
        st.markdown("""
        <div style="text-align:center;padding:60px 20px;">
            <div style="font-size:4rem;margin-bottom:16px;">📂</div>
            <div style="font-family:'Space Grotesk',sans-serif;font-size:1.2rem;font-weight:600;color:#F1F5F9;margin-bottom:8px;">Knowledge base is empty</div>
            <div style="color:#64748B;font-size:0.87rem;">Upload PDF documents using the sidebar to build your knowledge base.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f'<div style="font-size:0.85rem;color:#94A3B8;margin-bottom:16px;">📚 {len(st.session_state.sources_list)} document(s) indexed</div>', unsafe_allow_html=True)
        for i, doc in enumerate(st.session_state.sources_list):
            dcol1, dcol2, dcol3 = st.columns([4, 1, 1])
            with dcol1:
                st.markdown(f"""
                <div style="background:rgba(255,255,255,0.04);border:1px solid rgba(124,58,237,0.2);border-radius:10px;padding:14px 18px;display:flex;align-items:center;gap:12px;">
                    <span style="font-size:1.5rem;">📄</span>
                    <div>
                        <div style="font-family:'Space Grotesk',sans-serif;font-weight:600;color:#F1F5F9;font-size:0.9rem;">{doc}</div>
                        <div style="color:#64748B;font-size:0.75rem;">Indexed in ChromaDB</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            with dcol2:
                if st.button("📝 Summarize", key=f"doc_sum_{i}", use_container_width=True):
                    st.session_state.sources_list  # trigger switch to summary tab
                    st.info(f"Go to the 📝 Smart Summary tab and select '{doc}'")
            with dcol3:
                if st.button("❓ Quiz", key=f"doc_quiz_{i}", use_container_width=True):
                    st.info(f"Go to the ❓ Quiz Me tab and select '{doc}'")
            st.markdown("<div style='margin-bottom:8px;'></div>", unsafe_allow_html=True)

        st.markdown('<hr class="fancy-divider">', unsafe_allow_html=True)
        st.markdown('<div style="color:#EF4444;font-size:0.8rem;margin-bottom:8px;">⚠️ Danger Zone</div>', unsafe_allow_html=True)
        if st.button("🗑 Clear All Chat Sessions", key="clear_all"):
            requests.delete(f"{API_URL}/session/{st.session_state.session_id}")
            st.session_state.messages = []
            st.session_state.session_id = str(uuid.uuid4())
            st.success("Chat sessions cleared.")