import re
import base64
import webbrowser
from datetime import datetime

import streamlit as st

from skills.news_api import get_latest_news
from utils.audio_tools import generate_audio_bytes, listen_for_command
from core.llm_engine import generate_ai_response  # <-- Connecting the Brain!

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="APEX AI",
    page_icon="⚡",
    layout="centered",
    initial_sidebar_state="expanded"
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
:root {
    --bg:        #05090F;
    --bg2:       #080E1A;
    --surface:   #0C1526;
    --border:    #112038;
    --accent:    #00BFFF;
    --accent2:   #00FFA0;
    --text:      #C4D6EE;
    --muted:     #304A68;
    --mono: "Courier New", Courier, monospace;
    --body: "Segoe UI", system-ui, -apple-system, sans-serif;
}

#MainMenu, footer, header { visibility: hidden; }

html, body, [class*="css"] {
    background: var(--bg);
    color: var(--text);
    font-family: var(--body);
}

.stApp {
    background:
        radial-gradient(ellipse at 15% 10%, #091828 0%, transparent 55%),
        radial-gradient(ellipse at 85% 85%, #071420 0%, transparent 55%),
        var(--bg);
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--bg2);
    border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] .block-container { padding-top: 1.6rem; }

.sb-brand { display:flex; align-items:center; gap:10px; margin-bottom:2px; }
.sb-icon  { font-size:1.5rem; filter:drop-shadow(0 0 8px #00BFFF); }
.sb-name  { font-family:var(--mono); font-size:1.25rem; font-weight:700; letter-spacing:.18em; color:#E0F0FF; }
.sb-ver   { font-size:.62rem; color:var(--muted); letter-spacing:.22em; text-transform:uppercase; margin-bottom:1.2rem; }

.sec-label {
    font-family: var(--mono);
    font-size: .58rem;
    letter-spacing: .3em;
    text-transform: uppercase;
    color: #1C3D5A;
    margin: 1.2rem 0 .45rem;
}
.pill {
    display:flex; align-items:center; gap:9px;
    padding:7px 12px; border-radius:8px;
    font-size:.8rem; font-weight:500;
    margin-bottom:5px; border:1px solid transparent;
}
.pill-green { background:rgba(0,255,160,.07); border-color:rgba(0,255,160,.2); color:#00FFA0; }
.pill-blue  { background:rgba(0,191,255,.07); border-color:rgba(0,191,255,.2); color:#00BFFF; }
.pill-dim   { background:rgba(255,255,255,.03); border-color:rgba(255,255,255,.06); color:#2A4A6A; }
.dot  { width:7px;height:7px;border-radius:50%;flex-shrink:0; }
.dot-g { background:#00FFA0; box-shadow:0 0 6px #00FFA0; animation:blink 2s infinite; }
.dot-b { background:#00BFFF; box-shadow:0 0 6px #00BFFF; }
.dot-d { background:#1A3050; }
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:.35} }

.skill-tag {
    display:inline-block;
    background:rgba(0,191,255,.09); border:1px solid rgba(0,191,255,.22);
    color:#00BFFF; border-radius:20px; padding:3px 11px;
    font-size:.73rem; margin:3px 3px 3px 0; font-weight:500;
}
.qref { font-size:.76rem; color:var(--muted); line-height:2; }
.qref code {
    background:#0A1A2E; padding:1px 7px; border-radius:4px;
    color:var(--accent); font-family:var(--mono); font-size:.73rem;
}

/* ── Hero ── */
.block-container { padding-top:0 !important; max-width:780px; }

.hero { text-align:center; padding:2.2rem 0 1.2rem; }
.orb {
    width:72px; height:72px; border-radius:50%;
    background: radial-gradient(circle at 35% 35%, #1E8FFF, #004A6E);
    box-shadow:0 0 28px #00BFFF70, 0 0 56px #00BFFF28;
    margin:0 auto 1.1rem;
    animation:breathe 3.5s ease-in-out infinite;
    display:flex; align-items:center; justify-content:center;
    font-size:1.9rem;
}
@keyframes breathe {
    0%,100% { box-shadow:0 0 28px #00BFFF70,0 0 56px #00BFFF28; transform:scale(1); }
    50%      { box-shadow:0 0 44px #00BFFFaa,0 0 80px #00BFFF45; transform:scale(1.05); }
}
.hero-title {
    font-family:var(--mono);
    font-size:2.2rem; font-weight:700;
    letter-spacing:.22em; color:#E0F0FF;
    text-shadow:0 0 28px #00BFFF50; margin-bottom:.3rem;
}
.hero-sub { color:#1E5070; font-size:.82rem; letter-spacing:.28em; text-transform:uppercase; }
.glow-line {
    border:none; height:1px;
    background:linear-gradient(90deg,transparent,#00BFFF35,transparent);
    margin:1.4rem 0 1rem;
}
.chips { display:flex; flex-wrap:wrap; gap:8px; justify-content:center; margin-bottom:1.2rem; }
.chip {
    background:rgba(0,191,255,.07); border:1px solid rgba(0,191,255,.2);
    color:#00BFFF; border-radius:20px; padding:4px 14px;
    font-size:.76rem; letter-spacing:.04em;
}

/* ── Chat messages ── */
[data-testid="stChatMessage"] {
    background:rgba(10,22,42,.65) !important;
    border:1px solid #0D2040 !important;
    border-radius:12px !important;
    margin-bottom:10px !important;
    backdrop-filter:blur(6px);
}
/* Give inner content breathing room so text doesn't touch border */
[data-testid="stChatMessage"] > div { padding:14px 18px !important; }

[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    border-color:#0C2E58 !important;
    background:rgba(0,40,80,.22) !important;
}

.ts { font-size:.66rem; color:#1E4060; margin-top:6px; letter-spacing:.05em; }

/* ── Chat input ── */
[data-testid="stChatInput"] textarea {
    background:rgba(10,20,40,.85) !important;
    border:1px solid #0D2A50 !important;
    border-radius:12px !important;
    color:var(--text) !important;
    font-family:var(--body) !important;
    font-size:.92rem !important;
    padding:12px 16px !important;
}
[data-testid="stChatInput"] textarea:focus {
    border-color:var(--accent) !important;
    box-shadow:0 0 0 2px #00BFFF18 !important;
}
[data-testid="stChatInput"] textarea::placeholder { color:#1E4060 !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width:4px; }
::-webkit-scrollbar-track { background:var(--bg); }
::-webkit-scrollbar-thumb { background:#0D2540; border-radius:2px; }
::-webkit-scrollbar-thumb:hover { background:#00BFFF40; }
</style>
""", unsafe_allow_html=True)


# ── Invisible Audio Player ────────────────────────────────────────────────────
def play_audio_seamlessly(audio_bytes: bytes) -> None:
    """Plays audio automatically in the background without a clunky UI."""
    if not audio_bytes:
        return
    b64 = base64.b64encode(audio_bytes).decode()
    st.markdown(
        f"""
        <audio autoplay="true">
            <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
        </audio>
        """,
        unsafe_allow_html=True,
    )


# ── TTS text cleaner ──────────────────────────────────────────────────────────
def clean_for_tts(text: str) -> str:
    text = re.sub(r'\*{1,3}(.*?)\*{1,3}', r'\1', text)   # bold / italic
    text = re.sub(r'`+([^`]*)`+', r'\1', text)            # inline code
    text = text.replace('`', '')
    text = re.sub(                                          # emojis
        r'[\U0001F300-\U0001F9FF\U00002600-\U000027BF'
        r'\U0001FA00-\U0001FA6F\u2300-\u23FF\u2700-\u27BF]+',
        '', text, flags=re.UNICODE)
    text = re.sub(r'^#{1,6}\s*', '', text, flags=re.MULTILINE)  # headers
    text = re.sub(r'^\s*[-•]\s*', '', text, flags=re.MULTILINE) # bullets
    text = re.sub(r'https?://\S+', '', text)               # URLs
    text = re.sub(r'\s+', ' ', text).strip()
    return text


# ── Command processor ─────────────────────────────────────────────────────────
def process_command(command: str, history: list) -> str:
    """Processes commands or routes them to the AI Brain."""
    cmd = command.lower().strip()
    if "open google" in cmd:
        webbrowser.open("https://google.com")
        return "Opening Google in your browser."
    elif "open youtube" in cmd:
        webbrowser.open("https://youtube.com")
        return "Opening YouTube in your browser."
    elif "news" in cmd:
        return get_latest_news()
    else:
        # Let the Gemini AI handle the conversation!
        return generate_ai_response(command, history)


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sb-brand">
      <span class="sb-icon">⚡</span>
      <span class="sb-name">APEX</span>
    </div>
    <div class="sb-ver">v1.1.0 · Core System</div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sec-label">System Status</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="pill pill-green"><div class="dot dot-g"></div>Interface &nbsp;·&nbsp; Online</div>
    <div class="pill pill-blue"><div class="dot dot-b"></div>Voice Output &nbsp;·&nbsp; Active</div>
    <div class="pill pill-green"><div class="dot dot-g"></div>AI Brain &nbsp;·&nbsp; Online</div>
    <div class="pill pill-dim"><div class="dot dot-d"></div>Vision &nbsp;·&nbsp; Offline</div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sec-label">Active Skills</div>', unsafe_allow_html=True)
    st.markdown("""
    <span class="skill-tag">Web Nav</span>
    <span class="skill-tag">News Feed</span>
    <span class="skill-tag">TTS Audio</span>
    <span class="skill-tag">Gemini LLM</span>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sec-label">Quick Reference</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="qref">
      <code>news</code> &nbsp; Latest headlines<br>
      <code>open google</code> &nbsp; Launch browser<br>
      <code>open youtube</code> &nbsp; Launch YouTube
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("Clear Conversation", use_container_width=True):
        st.session_state.messages = [{
            "role": "assistant",
            "content": "Memory cleared. Systems re-initialized. How can I assist?",
            "time": datetime.now().strftime("%H:%M")
        }]
        st.rerun()


# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="orb">⚡</div>
  <div class="hero-title">APEX AI</div>
  <div class="hero-sub">Personal Desktop Intelligence</div>
</div>
<hr class="glow-line">
<div class="chips">
  <span class="chip">news</span>
  <span class="chip">open google</span>
  <span class="chip">open youtube</span>
</div>
""", unsafe_allow_html=True)


# ── Session state ─────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = [{
        "role": "assistant",
        "content": "Systems online. APEX is ready — issue a command or speak your query.",
        "time": datetime.now().strftime("%H:%M")
    }]


# ── Chat history ──────────────────────────────────────────────────────────────
for msg in st.session_state.messages:
    avatar = "⚡" if msg["role"] == "assistant" else "👤"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])
        st.markdown(f'<div class="ts">{msg.get("time","")}</div>', unsafe_allow_html=True)


# ── Input ─────────────────────────────────────────────────────────────────────
# Create a row for the Voice Input button
col1, col2 = st.columns([1, 5])

with col1:
    # When this button is clicked, trigger the microphone
    if st.button("🎤 Speak", use_container_width=True):
        with st.spinner("Listening..."):
            voice_prompt = listen_for_command()
            
        if voice_prompt and not voice_prompt.startswith("Error"):
            # If successful, process the spoken command exactly like a typed one
            now = datetime.now().strftime("%H:%M")
            st.session_state.messages.append({"role": "user", "content": voice_prompt, "time": now})
            
            # Add it to the screen instantly so the user sees what they said
            st.rerun() 
        else:
            # Show the error message (e.g., "Didn't hear anything")
            st.error(voice_prompt)

# Check if there is a pending spoken command OR a newly typed command
prompt = st.chat_input("Issue a command to APEX…")

# If the user typed something, handle it normally
if prompt:
    now = datetime.now().strftime("%H:%M")
    st.session_state.messages.append({"role": "user", "content": prompt, "time": now})

# This logic runs if the user EITHER typed a prompt OR if the last message in history is from the user (via voice)
if st.session_state.messages[-1]["role"] == "user":
    user_msg = st.session_state.messages[-1]["content"]
    
    # We only show the user message bubble if they JUST typed it, 
    # to avoid double-printing the voice command that triggered the rerun above.
    with st.chat_message("user", avatar="👤"):
        st.markdown(user_msg)
        st.markdown(f'<div class="ts">{st.session_state.messages[-1]["time"]}</div>', unsafe_allow_html=True)

    # Process the command (Voice or Typed)
    response = process_command(user_msg, st.session_state.messages[:-1]) # Pass history EXCLUDING the current message
    resp_time = datetime.now().strftime("%H:%M")

    with st.chat_message("assistant", avatar="⚡"):
        st.markdown(response)
        st.markdown(f'<div class="ts">{resp_time}</div>', unsafe_allow_html=True)

        spoken = clean_for_tts(response)
        audio_bytes = generate_audio_bytes(spoken)
        
        if audio_bytes:
            play_audio_seamlessly(audio_bytes)

    st.session_state.messages.append({"role": "assistant", "content": response, "time": resp_time})