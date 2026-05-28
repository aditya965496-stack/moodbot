import time
import threading
from pynput import keyboard, mouse

class BehaviorEngine:
    def __init__(self, window_size=30.0):
        self.window_size = window_size
        self.running = False
        
        # Keyboard metrics
        self.keystrokes = 0
        self.backspaces = 0
        self.last_key_time = time.time()
        
        # Mouse metrics
        self.mouse_clicks = 0
        self.mouse_movements = 0
        self.last_mouse_time = time.time()
        
        self.keyboard_listener = None
        self.mouse_listener = None

    def start(self):
        self.running = True
        self.keyboard_listener = keyboard.Listener(on_press=self._on_press)
        self.mouse_listener = mouse.Listener(on_click=self._on_click, on_move=self._on_move)
        
        self.keyboard_listener.start()
        self.mouse_listener.start()

    def stop(self):
        self.running = False
        if self.keyboard_listener:
            self.keyboard_listener.stop()
        if self.mouse_listener:
            self.mouse_listener.stop()

    def _on_press(self, key):
        if not self.running: return
        self.keystrokes += 1
        self.last_key_time = time.time()
        if key == keyboard.Key.backspace:
            self.backspaces += 1

    def _on_click(self, x, y, button, pressed):
        if not self.running: return
        if pressed:
            self.mouse_clicks += 1
            self.last_mouse_time = time.time()

    def _on_move(self, x, y):
        if not self.running: return
        self.mouse_movements += 1
        self.last_mouse_time = time.time()

    def get_and_reset_metrics(self):
        now = time.time()
        
        # Calculate derived metrics
        minutes = self.window_size / 60.0
        wpm = (self.keystrokes / 5.0) / minutes if minutes > 0 else 0
        error_rate = self.backspaces / self.keystrokes if self.keystrokes > 0 else 0
        
        idle_time = min(now - self.last_key_time, now - self.last_mouse_time)
        
        metrics = {
            "wpm": wpm,
            "error_rate": error_rate,
            "mouse_clicks": self.mouse_clicks,
            "mouse_movements": self.mouse_movements,
            "idle_time": idle_time
        }
        
        # Reset counters
        self.keystrokes = 0
        self.backspaces = 0
        self.mouse_clicks = 0
        self.mouse_movements = 0
        
        return metrics
