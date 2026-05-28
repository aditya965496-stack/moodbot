import cv2
from deepface import DeepFace
import time
import threading

class EmotionEngine:
    def __init__(self, inference_interval=5.0):
        self.inference_interval = inference_interval
        self.current_emotion = "Neutral"
        self.confidence = 0.0
        self.running = False
        self.thread = None
        self.cap = None

    def start(self):
        self.running = True
        self.cap = cv2.VideoCapture(0)
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join()
        if self.cap:
            self.cap.release()

    def _run_loop(self):
        while self.running:
            if self.cap and self.cap.isOpened():
                ret, frame = self.cap.read()
                if ret:
                    try:
                        # DeepFace emotion analysis
                        results = DeepFace.analyze(frame, actions=['emotion'], enforce_detection=False, silent=True)
                        if isinstance(results, list):
                            result = results[0]
                        else:
                            result = results
                        
                        dominant_emotion = result['dominant_emotion']
                        emotion_scores = result['emotion']
                        
                        # Map DeepFace emotions to MoodBoard states
                        if dominant_emotion in ['happy', 'neutral']:
                            self.current_emotion = 'Neutral' if dominant_emotion == 'neutral' else 'Happy'
                        elif dominant_emotion in ['fear', 'angry']:
                            self.current_emotion = 'Stressed'
                        elif dominant_emotion in ['surprise']:
                            self.current_emotion = 'Anxious'
                        elif dominant_emotion == 'sad':
                            self.current_emotion = 'Zoned-Out'
                        else:
                            self.current_emotion = 'Neutral'
                            
                        self.confidence = emotion_scores.get(dominant_emotion, 0.0) / 100.0

                    except Exception as e:
                        print(f"Emotion detection error: {repr(e)}")
                        self.current_emotion = "No Data"
                        self.confidence = 0.0
            
            time.sleep(self.inference_interval)

    def get_latest_state(self):
        return {"emotion": self.current_emotion, "confidence": self.confidence}
