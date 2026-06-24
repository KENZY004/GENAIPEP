import os
import streamlit as st
from dotenv import load_dotenv
from langchain_mistralai import ChatMistralAI
from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    SystemMessage,
)

load_dotenv()

# -----------------------------------------------------------------------------
# Page Config
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Mistral Chat",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="expanded",
)

# -----------------------------------------------------------------------------
# Custom CSS
# -----------------------------------------------------------------------------
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        .stApp {
            background: linear-gradient(
                135deg,
                #0f1220 0%,
                #1a1d35 50%,
                #11142a 100%
            );
        }

        #MainMenu, header, footer {
            visibility: hidden;
        }

        .chat-header {
            background: linear-gradient(
                120deg,
                #7c3aed,
                #2563eb
            );
            padding: 28px 32px;
            border-radius: 18px;
            margin-bottom: 24px;
            box-shadow: 0 10px 30px rgba(124,58,237,0.25);
        }

        .chat-header h1 {
            color: white;
            margin: 0;
            font-size: 28px;
            font-weight: 700;
        }

        .chat-header p {
            color: rgba(255,255,255,0.85);
            margin-top: 6px;
            font-size: 14px;
        }

        [data-testid="stChatMessage"] {
            background: rgba(255,255,255,0.04);
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 16px;
            padding: 6px;
            margin-bottom: 10px;
        }

        [data-testid="stChatInput"] textarea {
            border-radius: 14px !important;
        }

        section[data-testid="stSidebar"] {
            background: #12152a;
        }

        .pill {
            display:inline-block;
            background: rgba(124,58,237,0.15);
            color:#c4b5fd;
            padding:4px 12px;
            border-radius:999px;
            font-size:12px;
            font-weight:600;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# Session State
# -----------------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------------------------------------------------------------
# Sidebar
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## ⚙️ Settings")

    api_key = st.text_input(
        "Mistral API Key",
        value=os.getenv("MISTRAL_API_KEY", ""),
        type="password",
    )

    model_name = st.selectbox(
        "Model",
        [
            "mistral-small-2603",
            "mistral-large-latest",
            "mistral-medium-latest",
            "open-mistral-nemo",
        ],
    )

    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.5,
        value=0.7,
        step=0.1,
    )

    st.divider()

    total_messages = len(st.session_state.messages)
    conversations = total_messages // 2

    st.markdown(
        f"""
        <span class="pill">Messages: {total_messages}</span>
        <span class="pill">Chats: {conversations}</span>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    # Export Chat
    if st.session_state.messages:
        chat_text = ""

        for msg in st.session_state.messages:
            role = "User" if msg["role"] == "user" else "Assistant"

            chat_text += (
                f"{role}: {msg['content']}\n\n"
            )

        st.download_button(
            label="📥 Download Chat",
            data=chat_text,
            file_name="chat_history.txt",
            mime="text/plain",
            use_container_width=True,
        )

    st.divider()

    st.caption(
        "Built with Streamlit • LangChain • Mistral AI"
    )

# -----------------------------------------------------------------------------
# Header
# -----------------------------------------------------------------------------
st.markdown(
    """
    <div class="chat-header">
        <h1>🤖 Mistral Chat</h1>
        <p>Fast AI chat powered by Mistral + LangChain</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# Display Chat History
# -----------------------------------------------------------------------------
for msg in st.session_state.messages:
    avatar = "🧑" if msg["role"] == "user" else "🤖"

    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# -----------------------------------------------------------------------------
# Chat Input
# -----------------------------------------------------------------------------
prompt = st.chat_input("Type your message...")

if prompt:

    if not api_key:
        st.error(
            "Please enter your Mistral API key in the sidebar."
        )
        st.stop()

    os.environ["MISTRAL_API_KEY"] = api_key

    # Store user message
    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt,
        }
    )

    with st.chat_message(
        "user",
        avatar="🧑",
    ):
        st.markdown(prompt)

    # -------------------------------------------------------------------------
    # Build Context
    # -------------------------------------------------------------------------
    history = [
        SystemMessage(
            content="""
You are a helpful AI assistant.

Rules:
- Give accurate answers.
- Be concise unless more detail is requested.
- Format code properly.
- Explain technical concepts clearly.
"""
        )
    ]

    # Only keep recent messages
    recent_messages = st.session_state.messages[-20:]

    for msg in recent_messages:
        if msg["role"] == "user":
            history.append(
                HumanMessage(content=msg["content"])
            )
        else:
            history.append(
                AIMessage(content=msg["content"])
            )

    # -------------------------------------------------------------------------
    # Generate Response
    # -------------------------------------------------------------------------
    with st.chat_message(
        "assistant",
        avatar="🤖",
    ):

        placeholder = st.empty()

        full_response = ""

        try:
            with st.status(
                "Thinking...",
                expanded=False,
            ):

                model = ChatMistralAI(
                    model=model_name,
                    temperature=temperature,
                    max_tokens=1000,
                )

                for chunk in model.stream(history):

                    if chunk.content:
                        full_response += chunk.content

                    placeholder.markdown(
                        full_response + "▌"
                    )

            placeholder.markdown(
                full_response
            )

        except Exception:
            full_response = (
                "⚠️ Unable to connect to Mistral. "
                "Please check your API key "
                "or internet connection."
            )

            placeholder.error(
                full_response
            )

    # Store assistant response
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": full_response,
        }
    )