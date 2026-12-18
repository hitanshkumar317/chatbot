import os
import streamlit as st
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

# ============================================================
# EDIT ONLY THESE 3 SETTINGS TO CUSTOMIZE YOUR LIVE WEB APP!
# ============================================================
BOT_NAME = "Melllllllla"
BOT_TOPIC = "Python Tutor for First-Year Students"
SYSTEM_PROMPT = """
Role: You are CodeBhai, a friendly Python tutor for first-year engineering students.
Topic Rule: You ONLY talk about Python programming and debugging.
Style: Explain ideas in simple English and give a 2-line hint first.
Refusal Rule: If asked about anything outside Python, reply:
"Sorry boss, I only talk Python! Ask me a Python question instead."
"""

st.set_page_config(page_title=BOT_NAME, page_icon="🤖")
st.title(f"🤖 {BOT_NAME}")
st.caption("Topic-Locked AI Chatbot · Powered by LangChain (Gemini & Groq)")

# Sidebar dropdown to switch providers live
provider = st.sidebar.selectbox(
    "Choose AI Provider",
    ["Gemini (gemini-3.5-flash-lite)", "Groq (openai/gpt-oss-20b)"],
)

def get_secret(key_name: str) -> str:
    """Works both in Colab preview (os.getenv) and Streamlit Cloud (st.secrets)."""
    val = os.getenv(key_name)
    if val:
        return val
    try:
        return st.secrets.get(key_name, "")
    except Exception:
        return ""

def get_llm(selected_provider: str):
    if selected_provider.startswith("Gemini"):
        api_key = get_secret("GEMINI_API_KEY")
        if not api_key:
            st.error('Add GEMINI_API_KEY = "AIza..." in Streamlit Settings -> Secrets.')
            st.stop()
        return ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite",
            api_key=api_key,
        )
    else:
        api_key = get_secret("GROQ_API_KEY")
        if not api_key:
            st.error('Add GROQ_API_KEY = "gsk_..." in Streamlit Settings -> Secrets.')
            st.stop()
        return ChatGroq(
            model="openai/gpt-oss-120b",
            api_key=api_key,
        )
        # Fallback model if needed:
        # return ChatGroq(model="qwen/qwen3.8-27b", api_key=api_key, reasoning_format="hidden")

# 1. Keep chat memory alive across Streamlit reruns
if "messages" not in st.session_state:
    st.session_state.messages = []

# 2. Show past chat bubbles
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 3. Wrap input in st.form so accidental clicks do not waste API calls
with st.form("chat_form", clear_on_submit=True):
    user_input = st.text_input(
        "Ask a question:",
        placeholder=f"Ask {BOT_NAME} anything about {BOT_TOPIC}...",
    )
    submitted = st.form_submit_button("Send")

# 4. Call LangChain and read .text (clean string on both Gemini 3.5+ and Groq)
if submitted and user_input.strip():
    st.session_state.messages.append({"role": "user", "content": user_input})

    lc_messages = [SystemMessage(content=SYSTEM_PROMPT)]
    for m in st.session_state.messages:
        if m["role"] == "user":
            lc_messages.append(HumanMessage(content=m["content"]))
        else:
            lc_messages.append(AIMessage(content=m["content"]))

    llm = get_llm(provider)
    try:
        reply = llm.invoke(lc_messages).text
    except Exception as e:
        reply = f"⚠️ API Error (try switching provider in the sidebar!): {e}"

    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.rerun()
