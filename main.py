import sys
import subprocess
from datetime import datetime, timedelta
import os
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QTimeEdit, QPushButton, 
                             QMessageBox, QGroupBox)
from PyQt6.QtCore import QTimer, Qt, QTime
from PyQt6.QtGui import QFont, QFontDatabase

DARK_THEME = """
* {
    font-family: "Comic Neue", "Comic Sans MS", cursive, sans-serif;
}
QMainWindow, QWidget { 
    background-color: #1e1e2e; 
    color: #cdd6f4;
}
QLabel { 
    color: #cdd6f4; 
    font-family: "Comic Neue", "Comic Sans MS", cursive, sans-serif;
}
QGroupBox {
    color: #a6adc8;
    font-size: 13px;
    font-weight: bold;
    border: 1px solid #45475a;
    border-radius: 8px;
    margin-top: 10px;
    padding-top: 12px;
    font-family: "Comic Neue", "Comic Sans MS", cursive, sans-serif;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 4px;
}
QTimeEdit {
    background-color: #313244;
    color: #cdd6f4;
    border: 2px solid #45475a;
    border-radius: 8px;
    padding: 6px;
    font-family: "Comic Neue", "Comic Sans MS", cursive, sans-serif;
}
QTimeEdit::up-button, QTimeEdit::down-button {
    background-color: #45475a;
    border-radius: 4px;
    width: 20px;
}
QPushButton {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 8px;
    padding: 8px 10px;
    font-size: 13px;
    font-family: "Comic Neue", "Comic Sans MS", cursive, sans-serif;
}
QPushButton:hover { 
    background-color: #45475a; 
}
QPushButton:pressed { 
    background-color: #585b70; 
}
QPushButton#action_btn {
    background-color: #89b4fa;
    color: #11111b;
    border: none;
    font-weight: bold;
    font-size: 16px;
    padding: 10px;
}
QPushButton#action_btn:hover { 
    background-color: #b4befe; 
}
QPushButton#preset_break_btn {
    background-color: #1e3a29;
    color: #a6e3a1;
    border: 1px solid #315c42;
    font-weight: bold;
}
QPushButton#preset_break_btn:hover {
    background-color: #2b523a;
}
QPushButton#preset_work_btn {
    background-color: #3d311d;
    color: #f9e2af;
    border: 1px solid #5e4b2d;
    font-weight: bold;
}
QPushButton#preset_work_btn:hover {
    background-color: #544428;
}
"""

class AlarmApp(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Load the custom font if available
        font_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ComicNeue-Bold.ttf")
        if os.path.exists(font_path):
            font_id = QFontDatabase.addApplicationFont(font_path)
            loaded_families = QFontDatabase.applicationFontFamilies(font_id)
            if loaded_families:
                self.font_family = loaded_families[0]
            else:
                self.font_family = "Comic Neue"
        else:
            self.font_family = "Comic Sans MS"
        
        self.setWindowTitle("Manjaro Alarm Clock")
        self.setFixedSize(440, 520)
        self.setStyleSheet(DARK_THEME)
        
        # UI Setup
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)
        self.layout.setSpacing(12)
        
        # Clock Display
        self.clock_label = QLabel("00:00:00", self)
        self.clock_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.clock_label.setFont(QFont(self.font_family, 44, QFont.Weight.Bold))
        self.layout.addWidget(self.clock_label)
        
        # Alarm Time Input
        self.alarm_input = QTimeEdit(self)
        self.alarm_input.setDisplayFormat("HH:mm")
        self.alarm_input.setFont(QFont(self.font_family, 24))
        self.alarm_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.alarm_input)

        # Status / Countdown Label
        self.status_label = QLabel("No alarm set", self)
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setFont(QFont(self.font_family, 12))
        self.status_label.setStyleSheet("color: #a6adc8;")
        self.layout.addWidget(self.status_label)
        
        # Action Button (Set / Cancel / Stop)
        self.set_alarm_btn = QPushButton("Set Alarm", self)
        self.set_alarm_btn.setObjectName("action_btn")
        self.set_alarm_btn.setFont(QFont(self.font_family, 16, QFont.Weight.Bold))
        self.set_alarm_btn.clicked.connect(self.toggle_alarm)
        self.layout.addWidget(self.set_alarm_btn)

        # Presets: Break
        break_group = QGroupBox("☕ Break Presets", self)
        break_group.setFont(QFont(self.font_family, 11, QFont.Weight.Bold))
        break_layout = QHBoxLayout(break_group)
        break_presets = [("5 min", 5), ("15 min", 15), ("20 min", 20), ("30 min", 30)]
        for label, minutes in break_presets:
            btn = QPushButton(label, self)
            btn.setObjectName("preset_break_btn")
            btn.setFont(QFont(self.font_family, 11, QFont.Weight.Bold))
            btn.clicked.connect(lambda _, m=minutes: self.apply_preset(m))
            break_layout.addWidget(btn)
        self.layout.addWidget(break_group)

        # Presets: Work
        work_group = QGroupBox("🎯 Work Presets", self)
        work_group.setFont(QFont(self.font_family, 11, QFont.Weight.Bold))
        work_layout = QHBoxLayout(work_group)
        work_presets = [("25 min", 25), ("45 min", 45), ("60 min", 60), ("90 min", 90)]
        for label, minutes in work_presets:
            btn = QPushButton(label, self)
            btn.setObjectName("preset_work_btn")
            btn.setFont(QFont(self.font_family, 11, QFont.Weight.Bold))
            btn.clicked.connect(lambda _, m=minutes: self.apply_preset(m))
            work_layout.addWidget(btn)
        self.layout.addWidget(work_group)
        
        # State Variables
        self.alarm_active = False
        self.target_alarm_datetime = None
        self.alarm_process = None
        
        # Timer for clock updates
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)
        
        self.update_time()

    def update_time(self):
        now = datetime.now()
        self.clock_label.setText(now.strftime("%H:%M:%S"))
        
        # Check audio process status if playing
        if self.alarm_process is not None:
            if self.alarm_process.poll() is not None:
                # Process finished automatically
                self.alarm_process = None
                if not self.alarm_active:
                    self.reset_button_state()
        
        # Check if alarm should trigger
        if self.alarm_active and self.target_alarm_datetime:
            remaining = int((self.target_alarm_datetime - now).total_seconds())
            if remaining > 0:
                mins, secs = divmod(remaining, 60)
                hrs, mins = divmod(mins, 60)
                if hrs > 0:
                    self.status_label.setText(f"Alarm in {hrs}h {mins}m {secs}s")
                else:
                    self.status_label.setText(f"Alarm in {mins}m {secs}s")
            else:
                self.trigger_alarm()

    def apply_preset(self, minutes: int):
        target_dt = datetime.now() + timedelta(minutes=minutes)
        self.alarm_input.setTime(QTime(target_dt.hour, target_dt.minute))
        self.set_alarm(preset_target_dt=target_dt)

    def toggle_alarm(self):
        if self.alarm_process is not None:
            self.stop_audio()
            self.reset_button_state()
            return

        if self.alarm_active:
            self.cancel_alarm()
        else:
            self.set_alarm()

    def set_alarm(self, preset_target_dt=None):
        now = datetime.now()
        if preset_target_dt is not None:
            alarm_dt = preset_target_dt.replace(second=0, microsecond=0)
        else:
            alarm_time = self.alarm_input.time()
            alarm_dt = now.replace(hour=alarm_time.hour(), minute=alarm_time.minute(), second=0, microsecond=0)
            if alarm_dt <= now:
                alarm_dt += timedelta(days=1)

        self.target_alarm_datetime = alarm_dt
        self.alarm_active = True
        
        self.set_alarm_btn.setText("Cancel Alarm")
        self.set_alarm_btn.setStyleSheet("background-color: #f38ba8; color: #11111b; font-weight: bold;")
        self.alarm_input.setEnabled(False)
        
        self.schedule_rtcwake(self.target_alarm_datetime)

    def cancel_alarm(self):
        self.alarm_active = False
        self.target_alarm_datetime = None
        self.status_label.setText("Alarm cancelled")
        self.reset_button_state()
        self.cancel_rtcwake()

    def reset_button_state(self):
        self.set_alarm_btn.setText("Set Alarm")
        self.set_alarm_btn.setStyleSheet("") # Reverts to stylesheet default ID style
        self.alarm_input.setEnabled(True)
        if not self.alarm_active:
            self.status_label.setText("No alarm set")

    def schedule_rtcwake(self, alarm_dt: datetime):
        timestamp = int(alarm_dt.timestamp())
        try:
            # Use argument vector (no shell=True) for security and robustness
            subprocess.Popen(["sudo", "rtcwake", "-m", "no", "-t", str(timestamp)])
        except Exception as e:
            QMessageBox.warning(self, "Hardware Wake Error", f"Could not set hardware wakeup:\n{e}")

    def cancel_rtcwake(self):
        try:
            # Disable hardware wakeup timer
            subprocess.Popen(["sudo", "rtcwake", "-m", "disable"])
        except Exception as e:
            print(f"Could not disable rtcwake: {e}")

    def trigger_alarm(self):
        self.alarm_active = False
        self.target_alarm_datetime = None
        self.status_label.setText("⏰ ALARM RINGING!")
        self.set_alarm_btn.setText("STOP ALARM!")
        self.set_alarm_btn.setStyleSheet("background-color: #f38ba8; color: #11111b; font-weight: bold;")
        self.alarm_input.setEnabled(True)
        
        # Audio Playback
        audio_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "samsung.mp3")
        if os.path.exists(audio_file):
            try:
                # Play loop via mpg123 with a 60-second automatic timeout
                self.alarm_process = subprocess.Popen(["timeout", "60s", "mpg123", "-q", "--loop", "-1", audio_file])
            except Exception as e:
                QMessageBox.warning(self, "Audio Error", f"Could not play alarm sound:\n{e}")
        else:
            QMessageBox.warning(self, "Missing Sound", f"Audio file not found at:\n{audio_file}")
            
        self.show()
        self.raise_()
        self.activateWindow()

    def stop_audio(self):
        if self.alarm_process is not None:
            try:
                self.alarm_process.terminate()
                self.alarm_process.wait(timeout=2)
            except Exception:
                try:
                    self.alarm_process.kill()
                except Exception:
                    pass
            self.alarm_process = None

    def closeEvent(self, event):
        # Clean up audio on window close
        self.stop_audio()
        super().closeEvent(event)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = AlarmApp()
    window.show()
    sys.exit(app.exec())
