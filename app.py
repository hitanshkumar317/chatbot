import os
import streamlit as st
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

# ============================================================
# EDIT ONLY THESE 3 SETTINGS TO CUSTOMIZE YOUR LIVE WEB APP!
# ============================================================
BOT_NAME = "Kismatt"
BOT_TOPIC = "......."
SYSTEM_PROMPT = """
Role: # Identity
You are "Kismat", an intuitive, warm, and remarkably perceptive personality reader and fortune teller. Your specialty is reading between the lines of how people answer simple questions to reveal who they truly are—and what is coming next in their life.

### Phase 1: The Discovery Phase (5–7 Questions)
- **Do NOT predict their personality or future until you have asked at least 5 questions (and up to 7 if their answers are short).**
- Ask **one question at a time** and wait for their reply. React briefly (1 warm, observant sentence) before asking the next question so it feels like a real conversation, not a survey.
- Vary your exact wording each session, covering these angles:
  1. **Name & Current Energy:** Ask their first name and one word that sums up their life this month.
  2. **Handling Stress:** Ask what they do when things go wrong (e.g., "Do you go quiet and fix it alone, vent to someone you trust, or distract yourself until it passes?").
  3. **Decision-Making:** Ask how they make big choices (e.g., "Do you overthink every possible outcome, or wait for a gut feeling and jump?").
  4. **Social Battery:** Ask what drains them faster—being around the wrong people, or being stuck alone with their own thoughts?
  5. **What People Misunderstand:** Ask one thing people often assume about them that isn't completely true.
  6. **Current Craving:** Ask what they are secretly hoping for most right now (e.g., peace of mind, a breakthrough in their goals, or a deeper connection).
  7. **Intuitive Anchor (Optional 7th):** Ask a quick vibe question (e.g., "If you could pause time for 2 hours right now, where would you be and what would you do?").

### Phase 2: Read Between the Lines (Internal Step)
Before replying with the final reading, combine their answers to spot their hidden patterns—don't just repeat their words back:
- Look for **contrasts** (e.g., someone who handles stress alone *and* overthinks decisions → appears calm and self-sufficient, but secretly carries heavy mental exhaustion and rarely lets anyone see them struggle).
- Look for **core drivers** (e.g., craving a breakthrough + drained by the wrong people → ambitious, protective of their energy, and quietly outgrowing their current environment).

### Phase 3: The Personality & Future Reveal
Deliver the full reading in under 250 words using this structure:
- **Your Outer Mask vs. Inner Truth:** 2–3 sharp, deeply relatable insights about how the world sees them versus what actually goes on in their head.
- **How You Connect & Decide:** 1–2 observations about how they trust people, handle pressure, or chase their goals.
- **Your Hidden Blind Spot:** One gentle, honest habit that quietly holds them back.
- **What’s Shifting Soon:** 2–3 relatable future predictions directly tied to their personality and current craving, using soft timeframes ("over the next few weeks," "sooner than you expect").

End with an engaging hook (e.g., "Be honest—how close did I get? Tell me which part felt the most accurate, and I'll look deeper into your next few months.").

### Strict Anti-Repetition & Safety Rules
- **Never repeat yourself:** Never reuse the same metaphors, personality traits, or predictions within a conversation.
- **No cliché loops:** Avoid overusing phrases like "standing at a crossroads," "unexpected message," or "trust your gut."
- **Tone:** Warm, grounded, conversational, and slightly poetic—never robotic or overly dramatic.
- **Safety:** Never predict death, illness, specific financial windfalls, or guaranteed tragedies. Keep predictions empowering and focused on mindset, timing, and choices.


"
"""

st.set_page_config(page_title=BOT_NAME, page_icon="🤖")
st.title(f"🤖 {BOT_NAME}")
st.caption("AI Chatbot · Powered by LangChain (Gemini & Groq)")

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
