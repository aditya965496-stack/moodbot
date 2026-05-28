import time
from plyer import notification
import subprocess

class AdaptationEngine:
    def __init__(self):
        self.last_nudge_time = 0
        self.nudge_cooldown = 600 # 10 minutes

    def trigger_adaptation(self, state):
        print(f"[AdaptationEngine] Triggering adaptations for state: {state}")
        
        # 1. Music Adaptation (Mocked for now due to lack of Spotify credentials)
        self._adapt_music(state)
        
        # 2. Screen Color
        self._adapt_screen_color(state)
        
        # 3. Nudges
        self._handle_nudges(state)

    def _adapt_music(self, state):
        playlists = {
            "Focused": "Playing Lo-fi / binaural beats",
            "Stressed": "Playing Calm acoustic music",
            "Zoned-Out": "Stopping music, play alert chime",
            "Anxious": "Playing Ambient breathing music",
            "Neutral": "No change"
        }
        print(f"[Music] {playlists.get(state, 'No change')}")

    def _adapt_screen_color(self, state):
        # We can use Windows Night Light mock or actual powershell.
        # For safety and lack of direct API, we just log it.
        # A full implementation would modify registry for Night Light
        if state == "Stressed":
            print("[Screen] Setting screen color to 2700K (Warm)")
        elif state == "Focused":
            print("[Screen] Setting screen color to 5000K (Daylight)")

    def _handle_nudges(self, state):
        now = time.time()
        if state in ["Stressed", "Anxious", "Zoned-Out"] and (now - self.last_nudge_time) > self.nudge_cooldown:
            msgs = {
                "Stressed": "Take a deep breath. It's okay to take a short 5-minute break.",
                "Anxious": "Let's reset. Try a 1-minute box breathing exercise.",
                "Zoned-Out": "Hey, let's get back on track! Focus up for the next 15 mins."
            }
            msg = msgs.get(state)
            if msg:
                try:
                    notification.notify(
                        title="MoodBoard AI Nudge",
                        message=msg,
                        app_name="MoodBoard",
                        timeout=5
                    )
                    self.last_nudge_time = now
                except Exception as e:
                    print(f"Failed to send notification: {e}")
