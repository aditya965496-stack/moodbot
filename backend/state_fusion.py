class StateFusionEngine:
    def __init__(self):
        self.current_fused_state = "Neutral"
        self.history = []
        
    def _evaluate_rules(self, emotion_data, behavior_data):
        emotion = emotion_data.get("emotion", "Neutral")
        wpm = behavior_data.get("wpm", 0)
        error_rate = behavior_data.get("error_rate", 0)
        idle_time = behavior_data.get("idle_time", 0)
        clicks = behavior_data.get("mouse_clicks", 0)
        
        # Idle override
        if idle_time > 90:
            return "Zoned-Out"
            
        if emotion in ["Fear", "Angry", "Stressed"] and wpm < 20 and error_rate > 0.1:
            return "Stressed"
            
        if emotion == "Anxious" or (emotion == "Surprise" and clicks > 30):
            return "Anxious"
            
        if emotion in ["Neutral", "Happy"] and 40 <= wpm <= 80 and error_rate < 0.05:
            return "Focused"
            
        if wpm < 5 and idle_time > 60:
            return "Zoned-Out"
            
        if emotion in ["Focused", "Stressed", "Zoned-Out", "Anxious"]:
            return emotion
            
        return "Neutral"

    def update_state(self, emotion_data, behavior_data):
        raw_state = self._evaluate_rules(emotion_data, behavior_data)
        
        self.history.append(raw_state)
        if len(self.history) > 2:
            self.history.pop(0)
            
        # Hysteresis: requires 2 consecutive identical readings to change state
        if len(self.history) == 2 and self.history[0] == self.history[1]:
            if self.current_fused_state != self.history[0]:
                self.current_fused_state = self.history[0]
                return True, self.current_fused_state # State changed
        
        return False, self.current_fused_state
