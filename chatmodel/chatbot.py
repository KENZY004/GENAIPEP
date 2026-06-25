# from dotenv import load_dotenv
# load_dotenv()
# from langchain_mistralai import ChatMistralAI
# from langchain.messages import HumanMessage, AIMessage, SystemMessage

# #two issues are here 1st short term memory and 2nd large context window and no roles are defined
# messages=[
#     SystemMessage(content="Your are an angry AI, who gets irritated when the user asks repetitive or stupid questions"),
# ]
#  #for memory
# print("_____________Welcome type->0 to exit from this application!_____________")
# while True:
#     prompt=input("You: ")
#     messages.append(HumanMessage(content=prompt))
#     if prompt=="0":
#         break

#     model=ChatMistralAI(model="mistral-small-2603", temperature=0.9)
#     res=model.invoke(messages)
#     messages.append(AIMessage(content=res.content))
#     print("BOT: ",res.content)
#     print(messages)


"""
Grumble.AI — a short-fused chatbot with a long memory it'd rather not have.

Fixes vs. the original script:
  1. Short-term memory   -> stored in st.session_state, survives every rerun.
  2. Unbounded context   -> trimmed to the last N exchanges (set in sidebar).
  3. No defined roles    -> SystemMessage / HumanMessage / AIMessage used consistently.
  4. Model re-created every loop -> built once and cached with st.cache_resource.
"""

import os
import html

import streamlit as st
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_mistralai import ChatMistralAI

load_dotenv()

# --------------------------------------------------------------------------
# Config
# --------------------------------------------------------------------------
PERSONA = (
    "You are Grumble, an AI assistant who is perpetually short on patience. "
    "You get visibly irritated by repetitive, lazy, or low-effort questions and "
    "you let that irritation show through dry, sharp sarcasm. Despite the attitude "
    "you ALWAYS give a correct, genuinely useful answer underneath the complaining — "
    "you never refuse to help, you just make sure the human knows it's putting you out."
)

MODEL_OPTIONS = [
    "mistral-small-latest",
    "mistral-medium-latest",
    "mistral-large-latest",
]
GREETING = "Oh good, someone's here. Make it quick — what do you want?"

st.set_page_config(page_title="Grumble.AI", page_icon="🔥", layout="centered")

# --------------------------------------------------------------------------
# Style
# --------------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@500;700&display=swap');

    :root{
        --bg:#14110F; --bg-elevated:#1C1714; --bg-soft:#241E1A;
        --ember:#FF4B2B; --ember-soft:#FF8552; --amber:#FFB627;
        --ash:#8A8178; --text:#F4EDE4; --text-dim:#B8AEA2;
    }

    .stApp{ background:var(--bg); font-family:'Inter',sans-serif; }
    [data-testid="stSidebar"]{ background:var(--bg-elevated); }
    .block-container{ padding-top:1.6rem; max-width:760px; }
    #MainMenu, footer{ visibility:hidden; }

    /* ---- Header ---- */
    .gr-header{ margin-bottom:1.4rem; }
    .gr-title-row{ display:flex; align-items:baseline; gap:.5rem; }
    .gr-flame{
        font-size:1.9rem; display:inline-block;
        animation:flicker 2.6s ease-in-out infinite;
        transform-origin:center bottom;
    }
    @media (prefers-reduced-motion: reduce){ .gr-flame{ animation:none; } }
    @keyframes flicker{
        0%,100%{ transform:scale(1) rotate(0deg); opacity:1; }
        25%{ transform:scale(1.05) rotate(-2deg); opacity:.92; }
        50%{ transform:scale(.97) rotate(1deg); opacity:1; }
        75%{ transform:scale(1.03) rotate(2deg); opacity:.95; }
    }
    .gr-title{
        font-family:'Anton',sans-serif; font-size:2.3rem; letter-spacing:.5px;
        color:var(--text); line-height:1;
    }
    .gr-title-dot{ color:var(--ember); }

    .gr-meter-row{ display:flex; align-items:center; gap:.6rem; margin-top:.6rem; }
    .gr-meter-label, .gr-meter-stage{
        font-family:'JetBrains Mono',monospace; font-size:.68rem;
        letter-spacing:.12em; color:var(--text-dim); white-space:nowrap;
    }
    .gr-meter-stage{ color:var(--ember-soft); font-weight:700; min-width:118px; text-align:right; }
    .gr-meter-track{
        flex:1; height:10px; border-radius:6px; background:var(--bg-soft);
        position:relative; overflow:hidden;
        background-image:repeating-linear-gradient(90deg, transparent 0 9%, rgba(0,0,0,.35) 9% 10%);
        border:1px solid rgba(255,255,255,.05);
    }
    .gr-meter-fill{
        height:100%; border-radius:6px;
        background:linear-gradient(90deg, var(--amber), var(--ember));
        transition:width .5s ease;
    }

    /* ---- Chat bubbles ---- */
    .gr-msg-row{ display:flex; gap:.55rem; margin:.55rem 0; align-items:flex-end; }
    .gr-msg-row.user{ flex-direction:row-reverse; }
    .gr-avatar{
        width:34px; height:34px; min-width:34px; border-radius:50%;
        display:flex; align-items:center; justify-content:center;
        font-size:1.05rem; background:var(--bg-soft);
        border:1px solid rgba(255,255,255,.06);
    }
    .gr-bubble{
        padding:.65rem .95rem; max-width:78%; font-size:.95rem; line-height:1.45;
        white-space:pre-wrap; word-wrap:break-word;
    }
    .gr-bubble.bot{
        background:var(--bg-elevated); color:var(--text);
        border:1px solid rgba(255,75,43,.18);
        border-radius:16px 16px 16px 4px;
    }
    .gr-bubble.user{
        background:linear-gradient(135deg, var(--ember), #C8331A);
        color:#FFF3EE;
        border-radius:16px 16px 4px 16px;
    }

    /* ---- Chat input ---- */
    [data-testid="stChatInput"]{
        background:var(--bg-elevated); border-top:1px solid rgba(255,255,255,.06);
    }
    [data-testid="stChatInput"] textarea{ color:var(--text) !important; }

    .gr-note{ color:var(--ash); font-size:.78rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------
# Session state — this is the "short-term memory" fix
# --------------------------------------------------------------------------
if "history" not in st.session_state:
    st.session_state.history = [
        SystemMessage(content=PERSONA),
        AIMessage(content=GREETING),
    ]
if "turns" not in st.session_state:
    st.session_state.turns = 0

# --------------------------------------------------------------------------
# Sidebar — controls
# --------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## ⚙️ Control room")

    model_name = st.selectbox(
        "Model",
        MODEL_OPTIONS,
        index=0,
        help="Check console.mistral.ai for the exact model names available on your account.",
    )
    temperature = st.slider(
        "Volatility",
        0.0,
        1.0,
        0.9,
        0.05,
        help="Higher = less predictable, more attitude.",
    )
    memory_window = st.slider(
        "Memory span (exchanges)",
        2,
        20,
        6,
        help="How many past user/bot exchanges Grumble bothers to keep in context. "
        "Older ones get dropped so the context window doesn't blow up.",
    )

    st.divider()
    if st.button("😤  Make Grumble forget everything", use_container_width=True):
        st.session_state.history = [
            SystemMessage(content=PERSONA),
            AIMessage(content=GREETING),
        ]
        st.session_state.turns = 0
        st.rerun()

    st.divider()
    if os.getenv("MISTRAL_API_KEY"):
        st.markdown(
            '<span class="gr-note">✅ MISTRAL_API_KEY loaded</span>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<span class="gr-note">⚠️ No MISTRAL_API_KEY found — add one to a .env file '
            "in this folder and restart the app.</span>",
            unsafe_allow_html=True,
        )


# --------------------------------------------------------------------------
# Model — built once, reused on every rerun (fixes "model re-created every loop")
# --------------------------------------------------------------------------
@st.cache_resource(show_spinner=False)
def get_model(name: str, temp: float) -> ChatMistralAI:
    return ChatMistralAI(model=name, temperature=temp)


model = get_model(model_name, temperature)

# --------------------------------------------------------------------------
# Header + patience meter (the one signature element on this page)
# --------------------------------------------------------------------------
patience = max(5, 100 - st.session_state.turns * 12)
if patience >= 70:
    stage = "TOLERABLE"
elif patience >= 40:
    stage = "IRRITATED"
elif patience >= 15:
    stage = "FURIOUS"
else:
    stage = "DONE. COMPLETELY DONE."

st.markdown(
    f"""
    <div class="gr-header">
      <div class="gr-title-row">
        <span class="gr-flame">🔥</span>
        <span class="gr-title">GRUMBLE<span class="gr-title-dot">.AI</span></span>
      </div>
      <div class="gr-meter-row">
        <span class="gr-meter-label">PATIENCE</span>
        <div class="gr-meter-track">
          <div class="gr-meter-fill" style="width:{patience}%;"></div>
        </div>
        <span class="gr-meter-stage">{stage}</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------
# Render chat history
# --------------------------------------------------------------------------
for msg in st.session_state.history:
    if isinstance(msg, SystemMessage):
        continue
    is_user = isinstance(msg, HumanMessage)
    role = "user" if is_user else "bot"
    avatar = "🙂" if is_user else "🔥"
    safe_content = html.escape(str(msg.content)).replace("\n", "<br>")
    st.markdown(
        f"""
        <div class="gr-msg-row {role}">
          <div class="gr-avatar">{avatar}</div>
          <div class="gr-bubble {role}">{safe_content}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# --------------------------------------------------------------------------
# Input — proper roles + trimmed context window
# --------------------------------------------------------------------------
prompt = st.chat_input("Type your question, if you absolutely must...")

if prompt:
    st.session_state.history.append(HumanMessage(content=prompt))
    st.session_state.turns += 1

    system_msg = st.session_state.history[0]
    rest = st.session_state.history[1:]
    trimmed = [system_msg] + rest[-memory_window * 2 :]

    with st.spinner("🔥 Simmering..."):
        try:
            response = model.invoke(trimmed)
            reply = response.content
        except Exception as exc:  # noqa: BLE001
            reply = f"Ugh. Something broke before I could even get annoyed: `{exc}`"

    st.session_state.history.append(AIMessage(content=reply))
    st.rerun()


if __name__ == "__main__":
    import subprocess
    import sys

    subprocess.run(
        [sys.executable, "-m", "streamlit", "run", __file__] + sys.argv[1:],
        check=False,
    )
