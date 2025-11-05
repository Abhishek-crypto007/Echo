import cv2
import speech_recognition as sr
from gtts import gTTS
import pygame
from fer.fer import FER

print("✅ Starting system checks...\n")

# --- 1️⃣ Camera Test ---
print("🎥 Checking camera...")
cam = cv2.VideoCapture(0)
if not cam.isOpened():
    print("❌ Camera not detected! Make sure it's connected and not used by another app.")
else:
    print("✅ Camera detected! Opening preview window for 3 seconds...")
    ret, frame = cam.read()
    if ret:
        cv2.imshow("Camera Test - Press any key to close", frame)
        cv2.waitKey(3000)
        cv2.destroyAllWindows()
    cam.release()

# --- 2️⃣ Microphone & Speech Recognition Test ---
print("\n🎙️ Checking microphone (say something when prompted)...")
recognizer = sr.Recognizer()

try:
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=1)
        print("🔊 Listening... speak now!")
        audio = recognizer.listen(source, timeout=5)
        print("🧠 Recognizing...")
        text = recognizer.recognize_google(audio)
        print("✅ You said:", text)
except sr.WaitTimeoutError:
    print("❌ No speech detected (timeout). Try again.")
except Exception as e:
    print("⚠️ Mic/Speech error:", e)

# --- 3️⃣ Text-to-Speech Test ---
print("\n🔈 Checking text-to-speech output...")
try:
    tts = gTTS("System check successful! Hello from Echo.")
    tts.save("check.mp3")
    pygame.mixer.init()
    pygame.mixer.music.load("check.mp3")
    pygame.mixer.music.play()
    print("✅ Audio played. You should hear 'System check successful!'")
    while pygame.mixer.music.get_busy():
        pass
except Exception as e:
    print("⚠️ Audio test failed:", e)

# --- 4️⃣ Emotion Detection Test ---
print("\n🙂 Checking emotion detection (using sample webcam frame)...")
try:
    detector = FER(mtcnn=True)
    cam = cv2.VideoCapture(0)
    ret, frame = cam.read()
    if ret:
        emotions = detector.detect_emotions(frame)
        if emotions:
            print("✅ Detected emotions:", emotions)
        else:
            print("⚠️ No face detected — try better lighting or move closer to camera.")
    cam.release()
except Exception as e:
    print("⚠️ Emotion detection failed:", e)

print("\n🏁 System check complete.")
