from fer.fer import FER
import cv2

class EmotionDetector:
    def __init__(self):
        self.detector = FER(mtcnn=True)

    def get_emotion(self, frame):
        try:
            result = self.detector.detect_emotions(frame)
            if result:
                emotion, score = max(result[0]['emotions'].items(), key=lambda x: x[1])
                return emotion
            else:
                return "neutral"
        except:
            return "neutral"
