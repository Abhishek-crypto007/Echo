from gtts import gTTS
import pygame
import os
import speech_recognition as sr

# ---------- Text-to-Speech ----------
def speak(text, emotion="neutral", lang="en"):
    tone_text = text
    if emotion == "happy":
        tone_text = text + "!"
    elif emotion == "sad":
        tone_text = text + "..."
    elif emotion == "angry":
        tone_text = "Hey! " + text

    tts = gTTS(tone_text, lang=lang)
    tts.save("temp.mp3")
    pygame.mixer.init()
    pygame.mixer.music.load("temp.mp3")
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        pass
    pygame.mixer.quit()
    os.remove("temp.mp3")

# ---------- Speech-to-Text ----------
def listen_to_speech():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        audio = recognizer.listen(source, phrase_time_limit=4)
    try:
        text = recognizer.recognize_google(audio)
        return text
    except:
        return "Could not understand audio"
