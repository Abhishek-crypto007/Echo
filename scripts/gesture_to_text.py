import mediapipe as mp
import cv2
import json

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

def detect_gesture(frame):
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(frame_rgb)

    if not result.multi_hand_landmarks:
        return None

    # 🧠 For now, just detect "hand up" as "Hello"
    for handLms in result.multi_hand_landmarks:
        mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)
        y_positions = [lm.y for lm in handLms.landmark]
        avg_y = sum(y_positions)/len(y_positions)
        if avg_y < 0.4:
            return "Hello"

    return None
