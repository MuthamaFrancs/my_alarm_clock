import sys
import subprocess
from datetime import datetime, timedelta
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QLabel, QTimeEdit, QPushButton, QSystemTrayIcon, 
                             QMenu, QMessageBox)
import os
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QFont, QAction, QFontDatabase

DARK_THEME = """
QMainWindow, QWidget { background-color: #1e1e2e; }
QLabel { color: #cdd6f4; }
QTimeEdit {
    background-color: #313244;
    color: #cdd6f4;
    border: 2px solid #45475a;
    border-radius: 8px;
    padding: 5px;
}
QTimeEdit::up-button, QTimeEdit::down-button {
    background-color: #45475a;
    border-radius: 4px;
    width: 20px;
}
QPushButton {
    background-color: #89b4fa;
    color: #11111b;
    border: none;
    border-radius: 8px;
    padding: 10px;
}
QPushButton:hover { background-color: #b4befe; }
QPushButton:pressed { background-color: #74c7ec; }
QPushButton:disabled { background-color: #45475a; color: #a6adc8; }
"""

class AlarmApp(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Load the custom handwriting font
        font_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ComicNeue-Bold.ttf")
        QFontDatabase.addApplicationFont(font_path)
        
        self.setWindowTitle("Francis' Alarm Clock")
        self.setFixedSize(400, 300)
        self.setStyleSheet(DARK_THEME)
        
        # UI Setup
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)
        
        # Clock Display
        self.clock_label = QLabel("00:00:00", self)
        self.clock_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.clock_label.setFont(QFont("Comic Neue", 48, QFont.Weight.Bold))
        self.layout.addWidget(self.clock_label)
        
        # Alarm Time Input
        self.alarm_input = QTimeEdit(self)
        self.alarm_input.setDisplayFormat("HH:mm")
        self.alarm_input.setFont(QFont("Comic Neue", 24))
        self.alarm_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.alarm_input)
        
        # Set Alarm Button
        self.set_alarm_btn = QPushButton("Set Alarm", self)
        self.set_alarm_btn.setFont(QFont("Comic Neue", 16, QFont.Weight.Bold))
        self.set_alarm_btn.clicked.connect(self.toggle_alarm)
        self.layout.addWidget(self.set_alarm_btn)
        
        # State
        self.alarm_active = False
        self.alarm_time = None
        self.alarm_process = None
        
        # Timer for updating clock
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)
        
        # Setup System Tray
        self.setup_tray()
        self.update_time()

    def setup_tray(self):
        self.tray_icon = QSystemTrayIcon(self)
        # default system icon
        self.tray_icon.setIcon(self.style().standardIcon(self.style().StandardPixmap.SP_ComputerIcon))
        
        tray_menu = QMenu()
        show_action = QAction("Show", self)
        show_action.triggered.connect(self.show)
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(QApplication.instance().quit)
        
        tray_menu.addAction(show_action)
        tray_menu.addAction(quit_action)
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()

    def update_time(self):
        current_time = datetime.now()
        self.clock_label.setText(current_time.strftime("%H:%M:%S"))
        
        if self.alarm_active and self.alarm_time:
            # Check if current time matches alarm time
            if current_time.hour == self.alarm_time.hour() and current_time.minute == self.alarm_time.minute():
                self.trigger_alarm()

    def toggle_alarm(self):
        if self.alarm_process is not None:
            self.alarm_process.terminate()
            self.alarm_process = None
            self.alarm_active = False
            self.set_alarm_btn.setText("Set Alarm")
            self.set_alarm_btn.setStyleSheet("")
            self.alarm_input.setEnabled(True)
            return

        if self.alarm_active:
            self.alarm_active = False
            self.set_alarm_btn.setText("Set Alarm")
            self.alarm_input.setEnabled(True)
        else:
            self.alarm_time = self.alarm_input.time()
            self.alarm_active = True
            self.set_alarm_btn.setText("Cancel Alarm")
            self.alarm_input.setEnabled(False)
            self.schedule_rtcwake()

    def schedule_rtcwake(self):
        # Calculate next occurrence of this time
        now = datetime.now()
        alarm_dt = now.replace(hour=self.alarm_time.hour(), minute=self.alarm_time.minute(), second=0, microsecond=0)
        
        # If the time has already passed today, set it for tomorrow
        if alarm_dt <= now:
            alarm_dt += timedelta(days=1)
            
        timestamp = int(alarm_dt.timestamp())
        
        # rtcwake -m no : sets the hardware clock to wake up at the time, but doesn't force sleep now.
        # using sudo instead of pkexec so it works silently
        try:
            cmd = f"sudo rtcwake -m no -t {timestamp}"
            # Run asynchronously so we don't block the UI
            subprocess.Popen(cmd, shell=True)
            print(f"Scheduled rtcwake for {alarm_dt}")
        except Exception as e:
            print(f"Failed to schedule rtcwake: {e}")

    def trigger_alarm(self):
        self.alarm_active = False
        self.set_alarm_btn.setText("STOP ALARM!")
        self.set_alarm_btn.setStyleSheet("background-color: #f38ba8; color: #11111b;")
        self.alarm_input.setEnabled(True)
        
        # Play custom mp3 sound continuously for up to 60 seconds
        try:
            audio_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "samsung.mp3")
            cmd = f"timeout 60s mpg123 -q --loop -1 '{audio_file}'"
            self.alarm_process = subprocess.Popen(cmd, shell=True)
        except Exception as e:
            print(f"Could not play sound: {e}")
            
        self.show() # Bring window to front
        self.activateWindow()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False) # Keep running in tray when closed
    window = AlarmApp()
    window.show()
    sys.exit(app.exec())
