import subprocess
from datetime import datetime
from PyQt6.QtWidgets import QMessageBox

class RTCWakeManager:
    @staticmethod
    def schedule_wakeup(alarm_dt: datetime, parent_widget=None):
        timestamp = int(alarm_dt.timestamp())
        try:
            subprocess.Popen(["sudo", "rtcwake", "-m", "no", "-t", str(timestamp)])
        except Exception as e:
            if parent_widget:
                QMessageBox.warning(parent_widget, "Hardware Wake Error", f"Could not set hardware wakeup:\n{e}")

    @staticmethod
    def cancel_wakeup():
        try:
            subprocess.Popen(["sudo", "rtcwake", "-m", "disable"])
        except Exception as e:
            print(f"Could not disable rtcwake: {e}")
