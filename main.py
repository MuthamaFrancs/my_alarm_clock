import sys
import os
from PyQt6.QtWidgets import QApplication, QMainWindow, QTabWidget
from PyQt6.QtCore import QTimer, QEvent
from PyQt6.QtGui import QIcon

from config import DARK_THEME, BASE_DIR
from audio import AudioManager
from models import TaskManager
from ui.fonts import get_app_font_family
from ui.alarm_tab import AlarmTab
from ui.tasks_tab import TasksTab
from ui.mini_overlay import MiniOverlayWidget

class AlarmApp(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.font_family = get_app_font_family()
        self.audio_manager = AudioManager()
        self.task_manager = TaskManager()
        
        self.setWindowTitle("Manjaro Alarm & Time Manager")
        # Fluid Responsive Window sizing with configurable minimum bounds
        self.setMinimumSize(420, 480)
        self.resize(480, 560)
        self.setStyleSheet(DARK_THEME)
        
        self.tabs = QTabWidget(self)
        self.setCentralWidget(self.tabs)
        
        self.alarm_tab = AlarmTab(self.font_family, self.audio_manager, parent=self)
        self.tasks_tab = TasksTab(
            self.font_family, 
            self.task_manager, 
            on_start_focus_cb=self.start_task_focus, 
            parent=self
        )
        
        clock_icon = QIcon(os.path.join(BASE_DIR, "assets", "icon_clock.svg"))
        target_icon = QIcon(os.path.join(BASE_DIR, "assets", "icon_target.svg"))
        
        self.tabs.addTab(self.alarm_tab, clock_icon, "Alarm Clock")
        self.tabs.addTab(self.tasks_tab, target_icon, "Goals & Tasks")
        
        self.alarm_tab.on_task_session_completed_cb = self.task_manager.save_tasks
        
        # Mini Overlay Floating Window
        self.mini_overlay = MiniOverlayWidget(
            self.font_family, 
            self.alarm_tab, 
            on_restore_cb=self.restore_from_mini,
            parent=None # Standalone floating window
        )
        self.alarm_tab.on_clock_tick_cb = self.mini_overlay.update_state
        self.alarm_tab.mini_mode_btn.clicked.connect(self.switch_to_mini)
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.alarm_tab.update_clock)
        self.timer.start(1000)

    def start_task_focus(self, minutes: int, title: str, task: dict = None):
        self.tabs.setCurrentIndex(0)
        status_msg = f"Focusing on: {title} ({minutes}m)"
        self.alarm_tab.apply_preset(minutes, custom_status=status_msg, task_title=title, task=task)

    def changeEvent(self, event):
        # Auto-switch to floating mini widget when user leaves the main window while a timer is active
        if event.type() == QEvent.Type.ActivationChange:
            if not self.isActiveWindow() and self.alarm_tab.alarm_active and not self.mini_overlay.isVisible():
                self.switch_to_mini()
        super().changeEvent(event)

    def switch_to_mini(self):
        self.hide()
        self.mini_overlay.show()

    def restore_from_mini(self):
        self.mini_overlay.hide()
        self.show()
        self.raise_()
        self.activateWindow()

    def closeEvent(self, event):
        self.audio_manager.stop_sound()
        if hasattr(self, 'mini_overlay'):
            self.mini_overlay.close()
        super().closeEvent(event)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = AlarmApp()
    window.show()
    sys.exit(app.exec())
