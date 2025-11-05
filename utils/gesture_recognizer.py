import mediapipe as mp
import cv2

class GestureRecognizer:
    def __init__(self):
        self.hands = mp.solutions.hands.Hands()
        self.mp_draw = mp.solutions.drawing_utils

    def recognize(self, frame):
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = self.hands.process(frame_rgb)
        gesture = "None"

        if result.multi_hand_landmarks:
            for hand_landmarks in result.multi_hand_landmarks:
                self.mp_draw.draw_landmarks(frame, hand_landmarks, mp.solutions.hands.HAND_CONNECTIONS)
                # Simple placeholder logic (can be expanded)
                if hand_landmarks.landmark[8].y < hand_landmarks.landmark[6].y:
                    gesture = "Hello"
                else:
                    gesture = "Help"

        return gesture, frame
