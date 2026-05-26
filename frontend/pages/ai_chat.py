# frontend/pages/ai_chat.py
import streamlit as st

st.set_page_config(page_title="AI Chat · AI Hackathon", page_icon="🤖", layout="wide")

from frontend.utils.session import require_login, get_token, get_username
from frontend.utils.api_client import chat_with_ai
from frontend.components.ui import render_sidebar, page_header, error_banner

require_login()
render_sidebar()

page_header("🤖 AI Chat", "Talk to the AI assistant (replace with your LLM)")

# ── Chat history in session state ─────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = None

# ── Render chat history ───────────────────────────────────────────
for msg in st.session_state.chat_history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ── Chat input ────────────────────────────────────────────────────
if prompt := st.chat_input("Type your message..."):
    # Show user message immediately
    st.session_state.chat_history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Call backend AI endpoint
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                result = chat_with_ai(
                    get_token(),
                    prompt,
                    st.session_state.conversation_id,
                )
                reply = result["reply"]
                st.session_state.conversation_id = result.get("conversation_id")
                st.markdown(reply)
                st.session_state.chat_history.append({"role": "assistant", "content": reply})
            except ValueError as e:
                error_banner(str(e))
            except Exception as e:
                error_banner(f"AI service error: {e}")

# ── Sidebar controls ──────────────────────────────────────────────
with st.sidebar:
    st.divider()
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.session_state.conversation_id = None
        st.rerun()
    st.caption(f"Conversation ID: `{st.session_state.conversation_id or 'New'}`")
