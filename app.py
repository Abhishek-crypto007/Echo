# app.py
import streamlit as st
import cv2
import mediapipe as mp
import threading
import queue
import time
import tempfile
import os

import speech_recognition as sr
from gtts import gTTS
import pygame
from fer.fer import FER

# ------------------------- Setup -------------------------
st.set_page_config(page_title="EchoHands — Conversation Mode (Live)", layout="wide")
st.title("EchoHands — Live Subtitles + Gesture → Speech")
st.caption("Continuous speech-to-text (subtitles) + gesture-triggered speech (for deaf/mute users)")

# Initialize pygame mixer (for playing TTS audio)
pygame.mixer.init()

# MediaPipe hands + FER (emotion)
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands_processor = mp_hands.Hands(min_detection_confidence=0.6, min_tracking_confidence=0.6)
emotion_detector = FER(mtcnn=True)  # may be slower; comment out if too slow

# Speech recognition objects
recognizer = sr.Recognizer()
mic = None

# Thread-safe queue for transcriptions
transcription_queue = queue.Queue()
# Shared state
if "listening" not in st.session_state:
    st.session_state.listening = False
if "last_transcription" not in st.session_state:
    st.session_state.last_transcription = ""
if "gesture_action_time" not in st.session_state:
    st.session_state.gesture_action_time = 0
if "last_gesture" not in st.session_state:
    st.session_state.last_gesture = None

# Small gesture -> phrase mapping
GESTURE_PHRASES = {
    "thumbs_up": "Yes",
    "thumbs_down": "No",
    "open_palm": "Please stop",
    "fist": "I need help",
    "victory": "Thank you",
    "point": "Snapshot saved",
}

# ---------------------- Utility functions ----------------------
def speak_text(text, lang="en"):
    """Generate TTS with gTTS and play it (non-blocking)."""
    try:
        tts = gTTS(text=text, lang=lang)
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as fp:
            tmp_path = fp.name
        tts.save(tmp_path)
        # play in separate thread to avoid blocking
        def _play(path):
            try:
                pygame.mixer.music.load(path)
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy():
                    time.sleep(0.1)
            except Exception:
                pass
            finally:
                try:
                    os.remove(path)
                except Exception:
                    pass
        threading.Thread(target=_play, args=(tmp_path,), daemon=True).start()
    except Exception as e:
        print("TTS error:", e)

def gesture_from_landmarks(landmarks):
    """
    Heuristic classifier for a handful of gestures using landmarks.
    landmarks: list of mp normalized landmarks (x,y,z)
    Returns: string key for gesture or None
    """
    # landmarks are normalized; compare y coordinates (lower y = higher on image)
    # We'll detect which fingers are "up" by tip vs pip (or wrist) relationship.
    tips_ids = {"thumb":4, "index":8, "middle":12, "ring":16, "pinky":20}
    pip_ids = {"thumb":2, "index":6, "middle":10, "ring":14, "pinky":18}

    fingers_up = {}
    try:
        # For thumb we compare x because it points sideways
        thumb_tip_x = landmarks[tips_ids["thumb"]].x
        thumb_ip_x  = landmarks[pip_ids["thumb"]].x
        fingers_up["thumb"] = thumb_tip_x < thumb_ip_x  # left-hand/thumb-up heuristics; okay for demo

        for name in ["index","middle","ring","pinky"]:
            tip_y = landmarks[tips_ids[name]].y
            pip_y = landmarks[pip_ids[name]].y
            fingers_up[name] = tip_y < pip_y  # tip above pip => finger up

        # Count how many fingers up (excluding thumb)
        count_fingers = sum([1 for k in ["index","middle","ring","pinky"] if fingers_up[k]])

        # Detect gestures
        # Thumbs up: thumb up, others down
        if fingers_up["thumb"] and count_fingers == 0:
            return "thumbs_up"
        # Thumbs down: thumb down and others down (approx)
        if (not fingers_up["thumb"]) and count_fingers == 0:
            # to differentiate from fist, check thumb posture relative to wrist (x)
            return "thumbs_down"
        # Open palm: all five up
        if fingers_up["thumb"] and count_fingers == 4:
            return "open_palm"
        # Victory/peace: index + middle up, others down
        if fingers_up["index"] and fingers_up["middle"] and not fingers_up["ring"] and not fingers_up["pinky"]:
            return "victory"
        # Point (index only)
        if fingers_up["index"] and not fingers_up["middle"] and not fingers_up["ring"] and not fingers_up["pinky"]:
            return "point"
        # Fist: none up
        if (not fingers_up["index"]) and (not fingers_up["middle"]) and (not fingers_up["ring"]) and (not fingers_up["pinky"]):
            return "fist"
    except Exception:
        return None
    return None
# ---------------------- Real-time Translation ----------------------
from deep_translator import GoogleTranslator

TARGET_LANG = "ta"  # Change to your desired language code, e.g., 'hi', 'es'

translation_placeholder = st.empty()
play_translation_btn = st.empty()

def translate_text(text, target_lang=TARGET_LANG):
    """Translate text using GoogleTranslator."""
    try:
        translated = GoogleTranslator(source='auto', target=target_lang).translate(text)
        return translated
    except Exception as e:
        print("Translation error:", e)
        return ""

def tts_translation(text):
    """Play translated text using gTTS."""
    try:
        tts = gTTS(text=text, lang=TARGET_LANG)
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as fp:
            tmp_path = fp.name
        tts.save(tmp_path)

        def _play(path):
            try:
                pygame.mixer.music.load(path)
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy():
                    time.sleep(0.1)
            finally:
                try:
                    os.remove(path)
                except Exception:
                    pass

        threading.Thread(target=_play, args=(tmp_path,), daemon=True).start()
    except Exception as e:
        print("TTS error:", e)

# ---------------- Speech recognition background ----------------
stop_listening_handle = None

def sr_callback(recognizer_obj, audio):
    """Called by listen_in_background in another thread."""
    try:
        text = recognizer_obj.recognize_google(audio)
        transcription_queue.put(text)
    except sr.UnknownValueError:
        # can't understand
        pass
    except Exception as e:
        print("SR callback error:", e)

def start_listening_background():
    global mic, stop_listening_handle
    if mic is None:
        mic = sr.Microphone()
    # adjust for ambient once
    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=1)
    stop_listening_handle = recognizer.listen_in_background(mic, sr_callback)
    st.session_state.listening = True

def stop_listening_background():
    global stop_listening_handle
    if stop_listening_handle:
        stop_listening_handle(wait_for_stop=False)
    st.session_state.listening = False

# ---------------- Streamlit UI (main) ----------------
col1, col2 = st.columns([2, 1])

# Left side: Camera and subtitles
with col1:
    st.subheader("📷 Camera & Gesture Detection")
    run_camera = st.checkbox("Enable Camera", value=False)

    video_placeholder = st.image([])
    subtitle_box = st.empty()
    emotion_box = st.empty()
    gesture_box = st.empty()

    if run_camera:
        cap = cv2.VideoCapture(0)
        # small cooldown so gesture speech doesn't repeat too fast
        gesture_cooldown = 2.0

        try:
            while run_camera:
                ret, frame = cap.read()
                if not ret:
                    st.warning("Unable to read from camera.")
                    break

                frame = cv2.flip(frame, 1)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                # Emotion detection (optional; comment out if slow)
                try:
                    em_results = emotion_detector.detect_emotions(rgb)
                    if em_results:
                        dominant = max(em_results[0]["emotions"], key=em_results[0]["emotions"].get)
                        emotion_box.info(f"Face Emotion: {dominant}")
                        # also overlay text
                        cv2.putText(frame, f"Emotion: {dominant}", (10, 30),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 0), 2)
                except Exception:
                    # skip emotion detection if it errors or too slow
                    pass

                # Hands detection
                results = hands_processor.process(rgb)
                detected_gesture = None
                if results.multi_hand_landmarks:
                    for hand_landmarks in results.multi_hand_landmarks:
                        mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                        gesture_key = gesture_from_landmarks(hand_landmarks.landmark)
                        if gesture_key:
                            detected_gesture = gesture_key
                            # Overlay gesture
                            cv2.putText(frame, f"Gesture: {gesture_key}", (10, 80),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)

                # Action on detected gesture (with cooldown and dedupe)
                now = time.time()
                if detected_gesture and (detected_gesture != st.session_state.last_gesture or (now - st.session_state.gesture_action_time) > gesture_cooldown):
                    st.session_state.last_gesture = detected_gesture
                    st.session_state.gesture_action_time = now

                    phrase = GESTURE_PHRASES.get(detected_gesture, None)
                    if detected_gesture == "point":
                        # snapshot
                        filename = f"snapshot_{int(now)}.jpg"
                        cv2.imwrite(filename, frame)
                        gesture_box.success(f"Snapshot saved: {filename}")
                        speak_text("Snapshot saved")
                    elif phrase:
                        gesture_box.info(f"Gesture action: {phrase}")
                        speak_text(phrase)
                    elif detected_gesture == "fist":
                        gesture_box.info("Fist detected — you may want help.")
                        speak_text("I need help")
                    else:
                        gesture_box.info(f"Detected: {detected_gesture}")
                        speak_text(detected_gesture)

                # Update subtitles from transcription queue (non-blocking)
                try:
                    while True:
                        new_text = transcription_queue.get_nowait()
                        # update the session var and UI
                        st.session_state.last_transcription = new_text
                except queue.Empty:
                    pass

                # show big subtitles overlay
                if st.session_state.last_transcription:
                    subtitle_box.markdown(f"### 📝 Live Subtitle: **{st.session_state.last_transcription}**")
                else:
                    subtitle_box.markdown("### 📝 Live Subtitle: (no speech detected)")

                # show frame
                video_placeholder.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

                # small delay
                time.sleep(0.03)  # approx ~30fps loop throttle

        except Exception as e:
            st.error(f"Camera loop error: {e}")
        finally:
            cap.release()
            hands_processor.close()

# Right side: Controls & Live Transcription + Translation
with col2:
    st.subheader("🎧 Speech → Text (Continuous Captions)")

    # Buttons to start/stop listening
    if not st.session_state.listening:
        if st.button("Start Continuous Captioning"):
            try:
                start_listening_background()
                st.success("Started listening in background.")
            except Exception as e:
                st.error(f"Could not start background listen: {e}")
    else:
        if st.button("Stop Continuous Captioning"):
            stop_listening_background()
            st.warning("Stopped listening.")

    st.markdown("---")

    # Placeholders for live transcription and translation
    live_transcription_box = st.empty()
    live_translation_box = st.empty()

    # Quick TTS action
    if st.button("🔊 Speak last subtitle (TTS)"):
        txt = st.session_state.last_transcription or "No text available"
        speak_text(txt)

    # Poll transcription queue in the background
    def update_transcription():
        while True:
            try:
                text = transcription_queue.get_nowait()
                st.session_state.last_transcription = text
            except queue.Empty:
                break

        # Update live subtitle
        if st.session_state.last_transcription:
            live_transcription_box.markdown(f"### 📝 Live Subtitle:\n**{st.session_state.last_transcription}**")
            # Translate live
            translated_text = translate_text(st.session_state.last_transcription)
            live_translation_box.markdown(f"### 🌐 Translation ({TARGET_LANG}):\n**{translated_text}**")
        else:
            live_transcription_box.markdown("### 📝 Live Subtitle: (no speech detected)")
            live_translation_box.markdown("### 🌐 Translation: (no speech detected)")

    # Run update every 0.5s
    while st.session_state.listening:
        update_transcription()
        time.sleep(0.5)


# Clean exit: stop background listener when app stops
def _cleanup():
    try:
        stop_listening_background()
    except Exception:
        pass

# Streamlit call to run cleanup when session ends
st.button("End Session (cleanup)", on_click=_cleanup)
