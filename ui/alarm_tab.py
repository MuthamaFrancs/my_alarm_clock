import os
from datetime import datetime, timedelta
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QTimeEdit, QPushButton, QGroupBox)
from PyQt6.QtCore import Qt, QTime
from PyQt6.QtGui import QFont, QIcon
from rtc import RTCWakeManager

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

class AlarmTab(QWidget):
    def __init__(self, font_family: str, audio_manager, parent=None):
        super().__init__(parent)
        self.font_family = font_family
        self.audio_manager = audio_manager
        
        self.alarm_active = False
        self.alarm_paused = False
        self.target_alarm_datetime = None
        self.paused_remaining_seconds = 0
        self.active_task_title = None
        self.active_task = None
        self.on_clock_tick_cb = None
        self.on_task_session_completed_cb = None
        
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        
        # Clock Display
        self.clock_label = QLabel("00:00:00", self)
        self.clock_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.clock_label.setFont(QFont(self.font_family, 42, QFont.Weight.Bold))
        layout.addWidget(self.clock_label)
        
        # Alarm Time Input
        self.alarm_input = QTimeEdit(self)
        self.alarm_input.setDisplayFormat("HH:mm")
        self.alarm_input.setFont(QFont(self.font_family, 24))
        self.alarm_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.alarm_input)

        # Status / Countdown Label
        self.status_label = QLabel("No alarm set", self)
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setFont(QFont(self.font_family, 12))
        self.status_label.setStyleSheet("color: #a6adc8;")
        layout.addWidget(self.status_label)
        
        # Action Buttons Row (Set/Cancel/Stop, Pause/Resume & Mini Mode)
        self.actions_layout = QHBoxLayout()
        
        self.set_alarm_btn = QPushButton("Set Alarm", self)
        self.set_alarm_btn.setObjectName("action_btn")
        self.set_alarm_btn.setFont(QFont(self.font_family, 15, QFont.Weight.Bold))
        self.set_alarm_btn.setIcon(QIcon(os.path.join(ASSETS_DIR, "icon_clock.svg")))
        self.set_alarm_btn.clicked.connect(self.toggle_alarm)
        self.actions_layout.addWidget(self.set_alarm_btn, stretch=2)
        
        self.pause_btn = QPushButton("Pause", self)
        self.pause_btn.setFont(QFont(self.font_family, 14, QFont.Weight.Bold))
        self.pause_btn.setStyleSheet("background-color: #f9e2af; color: #11111b;")
        self.pause_btn.setIcon(QIcon(os.path.join(ASSETS_DIR, "icon_pause.svg")))
        self.pause_btn.clicked.connect(self.toggle_pause)
        self.pause_btn.setVisible(False)
        self.actions_layout.addWidget(self.pause_btn, stretch=1)
        
        self.mini_mode_btn = QPushButton("Mini", self)
        self.mini_mode_btn.setFont(QFont(self.font_family, 14, QFont.Weight.Bold))
        self.mini_mode_btn.setStyleSheet("background-color: #89b4fa; color: #11111b;")
        self.mini_mode_btn.setIcon(QIcon(os.path.join(ASSETS_DIR, "icon_minimize.svg")))
        self.mini_mode_btn.setToolTip("Switch to Floating Mini Focus Widget")
        self.mini_mode_btn.setVisible(False)
        self.actions_layout.addWidget(self.mini_mode_btn, stretch=1)
        
        layout.addLayout(self.actions_layout)

        # Presets: Energy Recharges / Breaks
        break_group = QGroupBox("Breaks & Naps", self)
        break_group.setFont(QFont(self.font_family, 11, QFont.Weight.Bold))
        break_layout = QVBoxLayout(break_group)
        break_row1 = QHBoxLayout()
        break_row2 = QHBoxLayout()
        
        break_presets = [
            ("Breather (5m)", 5, break_row1),
            ("Pause (15m)", 15, break_row1),
            ("Power Nap (20m)", 20, break_row2),
            ("Unwind (30m)", 30, break_row2),
        ]
        for label, minutes, row in break_presets:
            btn = QPushButton(label, self)
            btn.setObjectName("preset_break_btn")
            btn.setFont(QFont(self.font_family, 10, QFont.Weight.Bold))
            btn.clicked.connect(lambda _, m=minutes: self.apply_preset(m))
            row.addWidget(btn)
            
        break_layout.addLayout(break_row1)
        break_layout.addLayout(break_row2)
        layout.addWidget(break_group)

    def update_clock(self):
        now = datetime.now()
        self.clock_label.setText(now.strftime("%H:%M:%S"))
        
        if not self.audio_manager.is_playing() and not self.alarm_active and self.set_alarm_btn.text() == "STOP ALARM!":
            self.reset_button_state()
        
        time_text_for_mini = "00:00"
        
        if self.alarm_active and self.target_alarm_datetime:
            if self.alarm_paused:
                mins, secs = divmod(self.paused_remaining_seconds, 60)
                hrs, mins = divmod(mins, 60)
                task_str = f"Task: {self.active_task_title}" if self.active_task_title else "Alarm"
                time_str = f"{hrs}h {mins}m {secs}s" if hrs > 0 else f"{mins}m {secs}s"
                time_text_for_mini = f"{mins:02d}:{secs:02d}"
                self.status_label.setText(f"Paused ({task_str}) - {time_str} remaining")
            else:
                remaining = int((self.target_alarm_datetime - now).total_seconds())
                if remaining > 0:
                    mins, secs = divmod(remaining, 60)
                    hrs, mins = divmod(mins, 60)
                    time_str = f"{hrs}h {mins}m {secs}s" if hrs > 0 else f"{mins}m {secs}s"
                    time_text_for_mini = f"{hrs * 60 + mins:02d}:{secs:02d}"
                    if self.active_task_title:
                        self.status_label.setText(f"Focusing on: {self.active_task_title} ({time_str} left)")
                    else:
                        self.status_label.setText(f"Alarm in {time_str}")
                else:
                    self.trigger_alarm()

        if self.on_clock_tick_cb:
            self.on_clock_tick_cb(time_text_for_mini, self.active_task_title, self.alarm_paused)

    def apply_preset(self, minutes: int, custom_status: str = None, task_title: str = None, task: dict = None):
        self.active_task_title = task_title
        self.active_task = task
        target_dt = datetime.now() + timedelta(minutes=minutes)
        self.alarm_input.setTime(QTime(target_dt.hour, target_dt.minute))
        self.set_alarm(preset_target_dt=target_dt)
        if custom_status:
            self.status_label.setText(custom_status)

    def toggle_pause(self):
        if not self.alarm_active or not self.target_alarm_datetime:
            return

        if not self.alarm_paused:
            # Pause alarm
            self.alarm_paused = True
            now = datetime.now()
            self.paused_remaining_seconds = max(0, int((self.target_alarm_datetime - now).total_seconds()))
            self.pause_btn.setText("Resume")
            self.pause_btn.setIcon(QIcon(os.path.join(ASSETS_DIR, "icon_play.svg")))
            self.pause_btn.setStyleSheet("background-color: #a6e3a1; color: #11111b; font-weight: bold;")
            RTCWakeManager.cancel_wakeup()
        else:
            # Resume alarm
            self.alarm_paused = False
            self.target_alarm_datetime = datetime.now() + timedelta(seconds=self.paused_remaining_seconds)
            self.pause_btn.setText("Pause")
            self.pause_btn.setIcon(QIcon(os.path.join(ASSETS_DIR, "icon_pause.svg")))
            self.pause_btn.setStyleSheet("background-color: #f9e2af; color: #11111b; font-weight: bold;")
            RTCWakeManager.schedule_wakeup(self.target_alarm_datetime, parent_widget=self)

    def toggle_alarm(self):
        if self.audio_manager.is_playing() or self.set_alarm_btn.text() == "STOP ALARM!":
            self.audio_manager.stop_sound()
            self.reset_button_state()
            return

        if self.alarm_active:
            self.cancel_alarm()
        else:
            self.active_task_title = None
            self.active_task = None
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
        self.alarm_paused = False
        
        self.set_alarm_btn.setText("Cancel Alarm")
        self.set_alarm_btn.setIcon(QIcon(os.path.join(ASSETS_DIR, "icon_stop.svg")))
        self.set_alarm_btn.setStyleSheet("background-color: #f38ba8; color: #11111b; font-weight: bold;")
        self.alarm_input.setEnabled(False)
        
        self.pause_btn.setText("Pause")
        self.pause_btn.setIcon(QIcon(os.path.join(ASSETS_DIR, "icon_pause.svg")))
        self.pause_btn.setStyleSheet("background-color: #f9e2af; color: #11111b; font-weight: bold;")
        self.pause_btn.setVisible(True)
        self.mini_mode_btn.setVisible(True)
        
        RTCWakeManager.schedule_wakeup(self.target_alarm_datetime, parent_widget=self)

    def cancel_alarm(self):
        self.alarm_active = False
        self.alarm_paused = False
        self.target_alarm_datetime = None
        self.active_task_title = None
        self.active_task = None
        self.status_label.setText("Alarm cancelled")
        self.reset_button_state()
        RTCWakeManager.cancel_wakeup()

    def reset_button_state(self):
        self.set_alarm_btn.setText("Set Alarm")
        self.set_alarm_btn.setIcon(QIcon(os.path.join(ASSETS_DIR, "icon_clock.svg")))
        self.set_alarm_btn.setStyleSheet("")
        self.alarm_input.setEnabled(True)
        self.pause_btn.setVisible(False)
        self.mini_mode_btn.setVisible(False)
        self.alarm_paused = False
        if not self.alarm_active:
            self.status_label.setText("No alarm set")

    def trigger_alarm(self):
        self.alarm_active = False
        self.alarm_paused = False
        self.target_alarm_datetime = None
        
        if self.active_task:
            self.active_task["session_completed"] = True
            if callable(self.on_task_session_completed_cb):
                self.on_task_session_completed_cb()
            self.active_task = None
            
        task_info = f" ({self.active_task_title})" if self.active_task_title else ""
        self.status_label.setText(f"ALARM RINGING!{task_info}")
        
        self.set_alarm_btn.setText("STOP ALARM!")
        self.set_alarm_btn.setIcon(QIcon(os.path.join(ASSETS_DIR, "icon_stop.svg")))
        self.set_alarm_btn.setStyleSheet("background-color: #f38ba8; color: #11111b; font-weight: bold;")
        self.alarm_input.setEnabled(True)
        self.pause_btn.setVisible(False)
        self.mini_mode_btn.setVisible(False)
        
        self.audio_manager.play_sound(parent_widget=self)
        
        top_window = self.window()
        if top_window:
            top_window.show()
            top_window.raise_()
            top_window.activateWindow()
