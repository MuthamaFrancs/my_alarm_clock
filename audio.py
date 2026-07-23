import os
import subprocess
from PyQt6.QtWidgets import QMessageBox
from config import AUDIO_FILE

class AudioManager:
    def __init__(self):
        self.process = None

    def is_playing(self) -> bool:
        if self.process is not None:
            if self.process.poll() is None:
                return True
            else:
                self.process = None
        return False

    def play_sound(self, parent_widget=None):
        if os.path.exists(AUDIO_FILE):
            try:
                self.process = subprocess.Popen(["timeout", "60s", "mpg123", "-q", "--loop", "-1", AUDIO_FILE])
            except Exception as e:
                if parent_widget:
                    QMessageBox.warning(parent_widget, "Audio Error", f"Could not play alarm sound:\n{e}")
        else:
            if parent_widget:
                QMessageBox.warning(parent_widget, "Missing Sound", f"Audio file not found at:\n{AUDIO_FILE}")

    def stop_sound(self):
        if self.process is not None:
            try:
                self.process.terminate()
                self.process.wait(timeout=2)
            except Exception:
                try:
                    self.process.kill()
                except Exception:
                    pass
            self.process = None
