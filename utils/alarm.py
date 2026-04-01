"""
Temperature Alarm Module
"""

import threading
import time
import os
import sys


class TemperatureAlarm:
    """Temperature safety system with audio alarms."""
    
    def __init__(self, threshold=42.0, alarm_file="assets/alarm.mp3", cooldown=10.0):
        self.threshold = threshold
        self.alarm_file = alarm_file
        self.cooldown = cooldown
        self._last_alarm_time = 0
        self._is_playing = False
        self.alarm_count = 0
        self.last_trigger_temp = None
    
    def set_threshold(self, threshold):
        """Set temperature threshold."""
        self.threshold = max(30.0, min(60.0, threshold))
    
    def check_temperature(self, temperature):
        """Check if temperature exceeds threshold."""
        if temperature <= self.threshold:
            return False
        
        current_time = time.time()
        if current_time - self._last_alarm_time < self.cooldown:
            return False
        
        if self._is_playing:
            return False
        
        self._trigger_alarm(temperature)
        return True
    
    def _trigger_alarm(self, temperature):
        """Trigger the alarm."""
        self._last_alarm_time = time.time()
        self.alarm_count += 1
        self.last_trigger_temp = temperature
        
        # Start alarm in separate thread
        thread = threading.Thread(target=self._play_alarm, daemon=True)
        thread.start()
    
    def _play_alarm(self):
        """Play alarm sound."""
        self._is_playing = True
        
        try:
            # Try system beep
            for _ in range(3):
                print('\a', end='', flush=True)
                time.sleep(0.5)
        except Exception:
            pass
        
        self._is_playing = False
    
    def get_status(self):
        """Get alarm status."""
        return {
            'threshold': self.threshold,
            'is_playing': self._is_playing,
            'alarm_count': self.alarm_count,
            'last_trigger_temp': self.last_trigger_temp
        }
    
    def is_critical(self, temperature):
        """Check if temperature is critical."""
        return temperature > self.threshold
    
    def get_warning_level(self, temperature):
        """Get warning level."""
        if temperature > self.threshold + 5:
            return "CRITICAL"
        elif temperature > self.threshold:
            return "DANGER"
        elif temperature > self.threshold - 5:
            return "WARNING"
        else:
            return "NORMAL"


def create_test_alarm_file(filepath="assets/alarm.mp3"):
    """Create assets directory if needed."""
    directory = os.path.dirname(filepath)
    if directory:
        os.makedirs(directory, exist_ok=True)
    return os.path.exists(filepath)