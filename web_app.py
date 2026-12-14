
import streamlit as st
from google import genai
from dotenv import load_dotenv
import os

load_dotenv()

st.set_page_config(
    page_title="StudyMate AI",
    page_icon="🎓",
    layout="wide"
)

# Get API key
try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
except Exception:
    API_KEY = os.getenv("GEMINI_API_KEY")

st.title("🎓 StudyMate AI")
st.caption("Your personal AI study assistant")

if not API_KEY:
    st.error("Gemini API key is missing.")
    st.stop()

MODEL = "gemini-3.8-flash"

# Store messages in Streamlit session
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar
with st.sidebar:
    st.title("StudyMate AI")

    if st.button("＋ New Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.caption("Powered by Google Gemini")
    st.caption("Made with Python and Streamlit")

# Display conversation
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User input
prompt = st.chat_input("Ask StudyMate anything...")

if prompt:
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("StudyMate is thinking..."):
            try:
                # Rebuild conversation history for each request
                history = []

                for msg in st.session_state.messages:
                    history.append({
                        "role": "user" if msg["role"] == "user" else "model",
                        "parts": [{"text": msg["content"]}]
                    })

                # Create a fresh client for this request
                client = genai.Client(api_key=API_KEY)

                try:
                    response = client.models.generate_content(
                        model=MODEL,
                        contents=history
                    )
                    answer = response.text or "No response received."
                finally:
                    client.close()

            except Exception as error:
                answer = f"Something went wrong: {error}"

        st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })
