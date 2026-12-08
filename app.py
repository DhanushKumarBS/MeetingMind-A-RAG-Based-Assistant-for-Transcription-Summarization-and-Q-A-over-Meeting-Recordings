from html import escape
import streamlit as st
import time
from dotenv import load_dotenv

load_dotenv()

from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarizer import summarize, generate_title
from core.extractor import extract_action_items, extract_key_decisions, extract_questions
from core.rag_engine import build_rag_chain, ask_question

# ─── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="MeetingMind | AI meeting notes",
    page_icon="✳️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bodoni+Moda:wght@400;500&family=DM+Sans:wght@400;500;600;700&display=swap');

:root {
    --bg: #faf9f7;
    --surface-soft: #f5f4f1;
    --border: #e8e5e0;
    --ink: #171718;
    --muted: #6f6d69;
    --accent: #26894f;
    --navy: #292840;
    --success: #18866b;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    color: var(--ink);
}

.stApp {
    background-color: var(--bg);
    background-image: linear-gradient(
        180deg,
        #258e50 0,
        #7cc891 19rem,
        #bde0c9 28rem,
        #d5d9f7 47rem,
        #faf9f7 74rem
    );
    background-repeat: no-repeat;
    background-size: 100% 74rem;
}

[data-testid="stHeader"], [data-testid="stToolbar"], footer { display: none !important; }
[data-testid="stMainBlockContainer"] { max-width: 1320px; padding-top: 0 !important; }

h1, h2, h3, h4, h5, h6 { color: var(--ink); }
[data-testid="stMarkdownContainer"] p { color: var(--ink); }
label { color: var(--muted) !important; font-size: 0.84rem !important; }

.brand-lockup {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    font-size: 1.35rem;
    font-weight: 700;
    letter-spacing: -0.06em;
    color: var(--ink);
}
.brand-mark {
    display: grid;
    width: 2.2rem;
    height: 2.2rem;
    place-items: center;
    border-radius: 50%;
    background: linear-gradient(145deg, #86d09b, var(--accent));
    color: white;
    font-size: 1.1rem;
    box-shadow: 0 5px 14px rgba(38, 137, 79, 0.24);
}
.eyebrow {
    color: var(--muted);
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}

.topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-sizing: border-box;
    width: 100vw;
    min-height: 4.8rem;
    margin-top: -1rem;
    margin-left: calc(50% - 50vw);
    padding: 0.7rem clamp(1.25rem, 6vw, 6rem);
    border: 1px solid rgba(23, 23, 24, 0.07);
    border-radius: 0 0 1.2rem 1.2rem;
    background: rgba(255, 255, 255, 0.94);
    box-shadow: 0 6px 24px rgba(48, 41, 35, 0.04);
}
.topbar-label {
    display: flex;
    align-items: center;
    gap: 1.75rem;
}
.nav-link {
    color: #33313a !important;
    font-size: 0.9rem;
    text-decoration: none !important;
}
.topbar-pill {
    padding: 0.65rem 1.25rem;
    border: 1px solid rgba(23, 23, 24, 0.1);
    border-radius: 999px;
    background: #f8f7f5;
    color: var(--ink) !important;
    font-size: 0.86rem;
    font-weight: 600;
    text-decoration: none !important;
    transition: background 0.2s, transform 0.2s;
}
.topbar-pill:hover {
    background: #eeece8;
    transform: translateY(-1px);
}
.hero {
    padding: 3rem 1rem 2rem;
    text-align: center;
}
.hero-ornament {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.9rem;
    margin: 0 auto 1.3rem;
    color: white;
}
.hero-ornament span {
    width: clamp(2.5rem, 7vw, 6rem);
    height: 1px;
    background: rgba(255, 255, 255, 0.85);
}
.hero-ornament i {
    font-size: 2rem;
    font-style: normal;
    line-height: 1;
}
.hero .eyebrow {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 1rem;
    color: #373657;
}
.hero .eyebrow::before, .hero .eyebrow::after {
    width: clamp(1.5rem, 8vw, 7rem);
    height: 1px;
    background: rgba(55, 54, 87, 0.25);
    content: "";
}
.hero-title {
    margin: 1.1rem auto 0;
    color: var(--ink);
    font-family: 'Bodoni Moda', Georgia, serif;
    font-size: clamp(3rem, 6.6vw, 6.4rem);
    font-weight: 400;
    letter-spacing: -0.045em;
    line-height: 1.08;
    white-space: nowrap;
}
.hero-title span { color: var(--ink); }
.hero-sub {
    max-width: 850px;
    margin: 1.2rem auto 0;
    color: #393844;
    font-size: clamp(1.05rem, 1.75vw, 1.4rem);
    line-height: 1.55;
}

.st-key-input_panel {
    max-width: 940px;
    margin: 0 auto 2.2rem;
    padding: 1.4rem 1.5rem 1.2rem;
    border: 1px solid rgba(23, 23, 24, 0.1);
    border-radius: 1.35rem;
    background: rgba(255, 255, 255, 0.88);
    box-shadow: 0 20px 60px rgba(63, 54, 45, 0.09);
}
.input-panel-heading {
    margin-bottom: 0.85rem;
    color: var(--ink);
    font-size: 0.98rem;
    font-weight: 700;
}
.input-panel-caption {
    margin-top: -0.45rem;
    margin-bottom: 1.1rem;
    color: var(--muted);
    font-size: 0.82rem;
}
.stTextInput > div > div > input,
.stSelectbox > div > div,
[data-baseweb="select"] > div {
    min-height: 3rem;
    border: 1px solid #e1ded9 !important;
    border-radius: 0.75rem !important;
    background: #fbfaf9 !important;
    color: var(--ink) !important;
    font-family: 'DM Sans', sans-serif !important;
}
[data-baseweb="select"] * {
    color: var(--ink) !important;
    opacity: 1 !important;
}
[data-testid="stSelectbox"] input[role="combobox"] {
    border: 0 !important;
    background: transparent !important;
    color: var(--ink) !important;
    -webkit-text-fill-color: var(--ink) !important;
    opacity: 1 !important;
}
[data-testid="stSelectbox"] svg { color: #454248 !important; opacity: 0.7; }
.stTextInput > div > div > input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(38, 137, 79, 0.12) !important;
}
.stTextInput input::placeholder { color: #8c8882 !important; opacity: 1; }
div[data-testid="stButton"] button {
    width: 100%;
    min-height: 3rem;
    border: 0 !important;
    border-radius: 999px !important;
    background: var(--navy) !important;
    color: white !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    transition: transform 0.2s, box-shadow 0.2s !important;
}
div[data-testid="stButton"] button,
div[data-testid="stButton"] button * { color: white !important; }
div[data-testid="stButton"] button:hover {
    transform: translateY(-2px);
    box-shadow: 0 9px 22px rgba(41, 40, 64, 0.2) !important;
}
div[data-testid="stButton"] button[kind="secondary"] {
    border: 1px solid var(--border) !important;
    background: white !important;
    color: var(--ink) !important;
}
div[data-testid="stButton"] button[kind="secondary"] * { color: var(--ink) !important; }

.capability-strip {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: clamp(1rem, 3vw, 2.5rem);
    max-width: 940px;
    margin: 2.5rem auto 1rem;
    color: #77747b;
    text-align: center;
}
.capability-item {
    font-size: 0.76rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}
.capability-dot { color: var(--accent); font-size: 1rem; }
.card {
    border: 1px solid rgba(23, 23, 24, 0.09);
    border-radius: 1.1rem;
    background: rgba(255, 255, 255, 0.88);
    box-shadow: 0 8px 28px rgba(48, 41, 35, 0.04);
    color: var(--ink);
}
.section-heading {
    margin: 1rem 0 1.25rem;
    font-family: 'Bodoni Moda', Georgia, serif;
    font-size: 2rem;
    letter-spacing: -0.025em;
    color: var(--ink);
}
.card {
    margin-bottom: 1rem;
    padding: 1.4rem 1.5rem;
}
.card-title {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.75rem;
    color: var(--muted);
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}
.card-content {
    color: var(--ink);
    font-size: 0.92rem;
    line-height: 1.75;
    white-space: pre-line;
}

.status-bar {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    margin: 0.4rem 0;
    padding: 0.7rem 0.8rem;
    border: 1px solid var(--border);
    border-radius: 0.75rem;
    background: white;
    color: var(--ink);
    font-size: 0.8rem;
}
.status-bar span { color: var(--ink); }
.st-key-status_panel {
    max-width: 940px;
    margin: 0 auto 2rem;
    padding: 1.2rem 1.4rem;
    border: 1px solid rgba(23, 23, 24, 0.09);
    border-radius: 1.1rem;
    background: rgba(255, 255, 255, 0.82);
}
.status-panel-title {
    margin-bottom: 0.75rem;
    color: var(--muted);
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.13em;
    text-transform: uppercase;
}
.status-bar { background: rgba(255, 255, 255, 0.8); }
.status-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
.dot-active { background: var(--accent); box-shadow: 0 0 8px rgba(38, 137, 79, 0.55); animation: pulse 1.5s infinite; }
.dot-done { background: var(--success); }
.dot-pending { background: #c9c6c1; }
@keyframes pulse { 50% { opacity: 0.4; } }

.chat-container {
    max-height: 420px;
    overflow-y: auto;
    margin-bottom: 1rem;
    padding: 1.2rem;
    border: 1px solid var(--border);
    border-radius: 1rem;
    background: white;
    color: var(--ink);
}
.chat-msg { display: flex; flex-direction: column; gap: 0.2rem; margin-bottom: 1rem; }
.chat-label { font-size: 0.67rem; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; }
.chat-bubble {
    display: inline-block;
    max-width: 90%;
    padding: 0.65rem 0.9rem;
    border-radius: 0.8rem;
    color: var(--ink);
    font-size: 0.88rem;
    line-height: 1.6;
    overflow-wrap: anywhere;
}
.empty-chat-icon { margin-bottom: 0.5rem; color: var(--accent); font-size: 2rem; }
.empty-chat-copy { color: var(--muted) !important; font-size: 0.85rem; }
.user-label { color: #256a3a; }
.bot-label { color: #514d7a; }
.user-bubble { align-self: flex-end; border: 1px solid #d1e8d6; background: #f2faf3; }
.bot-bubble { align-self: flex-start; border: 1px solid #e1e0f3; background: #f4f4ff; }

hr { border: 0 !important; border-top: 1px solid rgba(23, 23, 24, 0.1) !important; margin: 1.5rem 0 !important; }
.transcript-box {
    max-height: 300px;
    overflow-y: auto;
    padding: 1.15rem;
    border: 1px solid var(--border);
    border-radius: 0.75rem;
    background: var(--surface-soft);
    color: #56534f;
    font-size: 0.86rem;
    line-height: 1.8;
    white-space: pre-wrap;
    word-break: break-word;
}
[data-testid="stExpander"] {
    border: 1px solid var(--border);
    border-radius: 1rem;
    background: white;
}
[data-testid="stAlert"] {
    border: 1px solid #f1c5ba;
    border-radius: 0.85rem;
    background: #fff3ef;
    color: #852e25;
}
[data-testid="stAlert"] * { color: #852e25 !important; }
.pipeline-notice {
    margin: 0.5rem 0;
    padding: 0.9rem 1rem;
    border: 1px solid #cce4d1;
    border-radius: 0.85rem;
    background: rgba(255, 255, 255, 0.9);
    color: #245c38;
    font-size: 0.9rem;
    font-weight: 600;
}
.stProgress > div > div > div { background: var(--accent) !important; }
.stSpinner > div { border-top-color: var(--accent) !important; }
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { border-radius: 999px; background: #d5d1cb; }
::-webkit-scrollbar-thumb:hover { background: #a7a29a; }

@media (max-width: 700px) {
    .hero { padding: 2.5rem 0.25rem 1.8rem; }
    .hero-title { font-size: clamp(2.6rem, 11vw, 4rem); white-space: normal; }
    .st-key-input_panel { padding: 1rem; }
    .topbar { gap: 0.5rem; padding: 0.7rem 0.9rem; }
    .topbar-label { gap: 0.5rem; }
    .topbar-label .nav-link { display: none; }
    .topbar-pill { padding: 0.55rem 0.8rem; font-size: 0.76rem; }
    .capability-strip { flex-wrap: wrap; row-gap: 0.75rem; }
}
</style>
""", unsafe_allow_html=True)

# ─── Session State Init ──────────────────────────────────────────────────────────
for key, default in {
    "result": None,
    "chat_history": [],
    "processing": False,
    "pipeline_done": False,
    "pipeline_steps": {},
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ─── Helpers ────────────────────────────────────────────────────────────────────
def step_status(steps: dict, key: str) -> str:
    s = steps.get(key, "pending")
    if s == "active":  return "dot-active"
    if s == "done":    return "dot-done"
    return "dot-pending"

def render_step_bar(label: str, key: str, icon: str):
    css = step_status(st.session_state.pipeline_steps, key)
    st.markdown(f"""
    <div class="status-bar">
        <div class="status-dot {css}"></div>
        <span>{icon} {label}</span>
    </div>""", unsafe_allow_html=True)

# ─── Main Area ──────────────────────────────────────────────────────────────────
st.markdown("""
<div class="topbar">
    <div class="topbar-label">
        <div class="brand-lockup"><span class="brand-mark">✳</span> MeetingMind</div>
        <a class="nav-link" href="#capabilities">How it works</a>
    </div>
    <a class="topbar-pill" href="#analysis-input">Start an analysis &nbsp; →</a>
</div>
<div class="hero">
    <div class="hero-ornament"><span></span><i>✳</i><span></span></div>
    <div class="eyebrow">A clearer way to meet</div>
    <div class="hero-title">Every meeting, <span>made clear.</span></div>
    <div class="hero-sub">Turn a recording into thoughtful notes, key decisions, and next steps — then ask your meeting anything.</div>
</div>
""", unsafe_allow_html=True)

with st.container(key="input_panel"):
    st.markdown('<div id="analysis-input" class="input-panel-heading">Start with a meeting recording</div>', unsafe_allow_html=True)
    st.markdown('<div class="input-panel-caption">Paste a YouTube link or enter the path to an audio or video file.</div>', unsafe_allow_html=True)
    source_col, language_col, button_col = st.columns([4.7, 1.4, 1.7], gap="medium")
    with source_col:
        source = st.text_input(
            "Video or audio source",
            placeholder="https://youtube.com/watch?v=... or /path/to/recording.mp4",
        )
    with language_col:
        language = st.selectbox("Language", ["english", "hinglish"], index=0)
    with button_col:
        st.markdown("<div style='height:1.75rem'></div>", unsafe_allow_html=True)
        run_btn = st.button("Analyse meeting", type="primary", use_container_width=True)

st.markdown("""
<div id="capabilities" class="capability-strip">
    <span class="capability-item">Transcribe</span>
    <span class="capability-dot">✳</span>
    <span class="capability-item">Summarise</span>
    <span class="capability-dot">✳</span>
    <span class="capability-item">Ask anything</span>
</div>
""", unsafe_allow_html=True)

# ── Run Pipeline ────────────────────────────────────────────────────────────────
if run_btn and not st.session_state.processing:
    st.session_state.processing = True
    if not source.strip():
        st.error("Please enter a YouTube URL or file path.")
        st.session_state.processing = False
    else:
        st.session_state.pipeline_done = False
        st.session_state.result = None
        st.session_state.chat_history = []
        st.session_state.pipeline_steps = {}

        progress_placeholder = st.empty()

        def update_step(key, state):
            st.session_state.pipeline_steps[key] = state

        try:
            with progress_placeholder.container():
                st.markdown(
                    '<div class="pipeline-notice">⚙️ Preparing your meeting analysis…</div>',
                    unsafe_allow_html=True,
                )

            update_step("audio", "active")
            chunks = process_input(source)
            update_step("audio", "done")

            update_step("transcript", "active")
            transcript = transcribe_all(chunks, language)
            update_step("transcript", "done")

            update_step("title", "active")
            title = generate_title(transcript)
            update_step("title", "done")

            update_step("summary", "active")
            summary = summarize(transcript)
            update_step("summary", "done")

            update_step("extract", "active")
            action_items  = extract_action_items(transcript)
            decisions     = extract_key_decisions(transcript)
            questions     = extract_questions(transcript)
            update_step("extract", "done")

            update_step("rag", "active")
            rag_chain = build_rag_chain(transcript)
            update_step("rag", "done")

            st.session_state.result = {
                "title": title,
                "transcript": transcript,
                "summary": summary,
                "action_items": action_items,
                "key_decisions": decisions,
                "open_questions": questions,
                "rag_chain": rag_chain,
            }
            st.session_state.pipeline_done = True
            st.session_state.processing = False
            progress_placeholder.markdown(
                '<div class="pipeline-notice">✅ Analysis complete!</div>',
                unsafe_allow_html=True,
            )
            time.sleep(0.5)
            progress_placeholder.empty()
            st.rerun()

        except Exception as e:
            for k in ["audio","transcript","title","summary","extract","rag"]:
                if st.session_state.pipeline_steps.get(k) == "active":
                    st.session_state.pipeline_steps[k] = "pending"
            st.session_state.processing = False
            progress_placeholder.error(f"❌ Error: {e}")

if st.session_state.pipeline_steps:
    with st.container(key="status_panel"):
        st.markdown('<div class="status-panel-title">Analysis steps</div>', unsafe_allow_html=True)
        status_columns = st.columns(3, gap="small")
        for index, (step, icon, label) in enumerate([
            ("audio", "🔊", "Audio processing"),
            ("transcript", "📝", "Transcription"),
            ("title", "🏷️", "Title generation"),
            ("summary", "📋", "Summarisation"),
            ("extract", "🔍", "Extraction"),
            ("rag", "🧠", "RAG engine"),
        ]):
            with status_columns[index % len(status_columns)]:
                render_step_bar(label, step, icon)

# ── Results ──────────────────────────────────────────────────────────────────────
if st.session_state.result:
    r = st.session_state.result

    st.markdown('<div class="section-heading">Meeting recap</div>', unsafe_allow_html=True)

    # Title banner
    st.markdown(f"""
    <div class="card">
        <div class="card-title">✳ &nbsp; Session title</div>
        <div style="font-family:'Bodoni Moda',Georgia,serif;font-size:1.8rem;color:var(--ink)">
            {escape(str(r['title']))}
        </div>
    </div>""", unsafe_allow_html=True)

    # Top row: summary + transcript
    col1, col2 = st.columns([3, 2], gap="medium")

    with col1:
        st.markdown(f"""
        <div class="card">
            <div class="card-title">📋 Summary</div>
            <div class="card-content">{escape(str(r['summary']))}</div>
        </div>""", unsafe_allow_html=True)

    with col2:
        with st.expander("📝 Full Transcript", expanded=False):
            st.markdown(f'<div class="transcript-box">{escape(str(r["transcript"]))}</div>', unsafe_allow_html=True)

    # Second row: action items | decisions | questions
    c1, c2, c3 = st.columns(3, gap="medium")

    with c1:
        st.markdown(f"""
        <div class="card">
            <div class="card-title">✅ Action Items</div>
            <div class="card-content">{escape(str(r['action_items']))}</div>
        </div>""", unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="card">
            <div class="card-title">🔑 Key Decisions</div>
            <div class="card-content">{escape(str(r['key_decisions']))}</div>
        </div>""", unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class="card">
            <div class="card-title">❓ Open Questions</div>
            <div class="card-content">{escape(str(r['open_questions']))}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")

    # ── RAG Chat ──────────────────────────────────────────────────────────────
    st.markdown('<div class="section-heading">Ask about this meeting</div>', unsafe_allow_html=True)

    # Chat history display
    if st.session_state.chat_history:
        chat_html = '<div class="chat-container">'
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                chat_html += f"""
                <div class="chat-msg" style="align-items:flex-end">
                    <span class="chat-label user-label">You</span>
                    <div class="chat-bubble user-bubble">{escape(str(msg['content']))}</div>
                </div>"""
            else:
                chat_html += f"""
                <div class="chat-msg" style="align-items:flex-start">
                    <span class="chat-label bot-label">🤖 Assistant</span>
                    <div class="chat-bubble bot-bubble">{escape(str(msg['content']))}</div>
                </div>"""
        chat_html += '</div>'
        st.markdown(chat_html, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="card" style="text-align:center;padding:2rem">
            <div class="empty-chat-icon">💬</div>
            <div class="empty-chat-copy">Ask anything about your meeting transcript</div>
        </div>""", unsafe_allow_html=True)

    # Chat input
    chat_col1, chat_col2 = st.columns([5, 1], gap="small")
    with chat_col1:
        user_input = st.text_input("Your question", placeholder="What were the main decisions made?", label_visibility="collapsed")
    with chat_col2:
        send_btn = st.button("Send →", use_container_width=True)

    if send_btn and user_input.strip():
        with st.spinner("Thinking…"):
            answer = ask_question(r["rag_chain"], user_input.strip())
        st.session_state.chat_history.append({"role": "user",      "content": user_input.strip()})
        st.session_state.chat_history.append({"role": "assistant", "content": answer})
        st.rerun()

    if st.session_state.chat_history:
        if st.button("🗑️ Clear Chat", type="secondary"):
            st.session_state.chat_history = []
            st.rerun()
