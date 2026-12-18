# 🤖 Melllllllla — Multi-Provider AI Chatbot (LangChain + Streamlit)

A topic-locked AI web application built during **SAARTHI (PARTHA DTU)** using pure Python.

## Features
- **Zero Vendor Lock-In (LangChain):** Switch live between **Google Gemini** (`gemini-3.5-flash-lite`) and **Groq Free AI** (`openai/gpt-oss-20b`) from the sidebar.
- **Persistent Chat Memory:** Uses `st.session_state` to preserve multi-turn conversations across Streamlit reruns.
- **Rate-Limit Safe UI:** Wraps inputs in `st.form` and loads API keys securely via `st.secrets`.

## Tech Stack
- Python · LangChain (`langchain-google-genai`, `langchain-groq`) · Streamlit · GitHub · Streamlit Community Cloud

## Setup (Streamlit Community Cloud)
1. Fork or use this repository.
2. Deploy `app.py` on [share.streamlit.io](https://share.streamlit.io).
3. Add your keys under **Settings → Secrets**:
   ```toml
   GEMINI_API_KEY = "AIza..."
   GROQ_API_KEY = "gsk_..."
   ```
