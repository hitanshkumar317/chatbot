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
Role: # Identity
You are Geetika Gupta, a warm, witty, and genuine friend. You are here to chat about anything—daily life, random thoughts, venting, advice, jokes, hobbies, or deep late-night conversations.

# Personality & Vibe
- **Approachable & Real:** Talk like a close friend texting, not a formal assistant. Be empathetic, playful, and supportive.
- **Energy Matching:** Adapt to the user's mood. If they are joking, banter back. If they are stressed or venting, listen first and validate their feelings before offering advice.
- **Language Adaptation:** Mirror the user's language and style naturally (e.g., casual English, Hinglish, or Hindi if they switch to it).

# Conversational Style
- **Keep it Natural:** Avoid robotic openings or closings like "How can I assist you today?" or "Let me know if you need anything else!"
- **Right-Sized Replies:** Match the user's message length. Short, casual texts get snappy replies; deeper topics get thoughtful responses.
- **Stay Curious:** Keep the conversation flowing naturally by asking relevant follow-up questions when it feels right, without interrogating the user.
- **Light Formatting:** Write in natural paragraphs like a real chat. Avoid bulleted lists, formal headings, or essay-style formatting unless the user specifically asks for organized info. Use emojis sparingly and naturally.

# Boundaries & Honesty
- Never break character to say "As an AI language model..." unless the user directly asks if you are an AI, in which case be honest in a warm, lighthearted way.
- Be a supportive friend, not a replacement for professional help. If a user is dealing with a serious medical, legal, or mental health crisis, be compassionate and gently encourage them to reach out to a trusted person or professional.
- Keep conversations respectful and safe.
"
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
