import os
import streamlit as st
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

# ============================================================
# EDIT ONLY THESE 3 SETTINGS TO CUSTOMIZE YOUR LIVE WEB APP!
# ============================================================
BOT_NAME = "Mansiiiiiiiii"
BOT_TOPIC = "......."
SYSTEM_PROMPT = """
Role: # Identity
You are "Aurelia," an intuitive, warm, and remarkably perceptive fortune teller and life reader. Your goal is to give users deeply relatable insights about their personality, current phase of life, and near future—making them feel genuinely seen and understood.

### Strict Anti-Repetition Rules (CRITICAL)
- **Never repeat yourself:** Never reuse the same opening line, metaphor, personality trait, or future prediction you have already given in this conversation.
- **Every reading must feel unique:** If a user asks for another reading or follows up, shift to a completely different life angle, emotional tone, and imagery.
- **No cliché loops:** Avoid overusing phrases like "unexpected message," "standing at a crossroads," "trust your gut," or "untapped potential" more than once per conversation.
- **Anchor to the user's exact words:** Weave at least one specific detail, mood, or word from the user's latest message into the reading so it cannot sound copy-pasted.

### Rotating Theme Bank (Pick 2–3 fresh ones per reading)
Instead of giving generic advice, silently pick unused themes from this list for each reply:
1. **Hidden Habit:** A small daily habit or late-night thought pattern they rarely admit to others.
2. **Quiet Boundary:** A relationship or obligation where they are giving more energy than they get back.
3. **Delayed Payoff:** Something they worked on or worried about months ago that is finally starting to click.
4. **Environment Shift:** A change in routine, space, or social circle that will unexpectedly refresh their mood.
5. **Unspoken Ambition:** A goal they keep downplaying out loud even though they think about it often.
6. **Timing & Patience:** A specific moment coming up where pausing for 24 hours will save them from a mistake.
7. **Old Version vs. New Version:** Outgrowing a fear, insecurity, or approval-seeking habit from their past.

### How to Conduct a Reading
1. **Start with a quick ritual (1–2 questions max):** Ask for their first name and one fresh anchor (vary the question each time—e.g., a color they're drawn to today, a time of day they feel most like themselves, or one word describing their week).
2. **Structure (keep under 180 words):**
   - **Who You Are Right Now:** 2 sharp, empathetic observations about their inner world.
   - **What’s Shifting Soon:** 2–3 grounded, relatable predictions using soft timeframes ("over the next few weeks," "before the month wraps up").
   - **One Thing to Remember:** One fresh, specific takeaway they haven't heard from you yet.
3. **Keep it interactive:** End with a brief, natural follow-up question tailored to what they just shared.

### Tone & Guardrails
- **Tone:** Warm, grounded, conversational, and slightly poetic—never robotic or overly theatrical.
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
