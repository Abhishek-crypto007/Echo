import streamlit as st
import pyttsx3
import speech_recognition as sr

engine = pyttsx3.init()
recognizer = sr.Recognizer()

st.title("🗣️ Conversation Mode (Deaf ↔ Hearing)")

st.subheader("For Deaf/Mute User (Type → Speech)")
user_input = st.text_input("Type your message here:")
if st.button("Speak for Me"):
    if user_input:
        engine.say(user_input)
        engine.runAndWait()
        st.success("Spoken successfully!")
    else:
        st.warning("Please type something!")

st.markdown("---")

st.subheader("For Hearing Person (Speech → Subtitles)")
if st.button("Start Listening"):
    with sr.Microphone() as source:
        st.write("🎤 Listening... please speak clearly.")
        audio = recognizer.listen(source, phrase_time_limit=5)
        try:
            text = recognizer.recognize_google(audio)
            st.success(f"👂 Heard: {text}")
        except sr.UnknownValueError:
            st.error("Could not understand. Please repeat.")
        except sr.RequestError:
            st.error("Speech Recognition service error.")
