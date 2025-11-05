import streamlit as st

st.set_page_config(page_title="EchoSense — Assistive Communication", layout="wide")

st.title("🧠 EchoSense — Assistive Communication System")
st.caption("Empowering communication for the Deaf and Mute community.")

st.markdown("""
Welcome to **EchoSense**, a two-mode intelligent communication assistant designed to bridge the gap using AI:

### 🎥 Gesture & Emotion Mode
- Detects hand gestures (yes, no, help, etc.)
- Reads emotions in real time
- Converts gestures to speech

### 💬 Conversation Mode
- Converts speech to live subtitles (speech → text)
- Text can be converted back to speech (text → speech)
- Ideal for real-time two-way communication

👉 Use the sidebar to switch between modes.
""")

st.info("Select a mode from the sidebar ➡️ to get started!")
