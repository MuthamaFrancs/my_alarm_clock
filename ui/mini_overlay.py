import os
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QSlider)
from PyQt6.QtCore import Qt, QPoint, QEvent
from PyQt6.QtGui import QFont, QIcon, QGuiApplication, QCursor

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

MINI_THEME = """
QWidget#mini_window {
    background-color: #1e1e2e;
    border: 2px solid #89b4fa;
    border-radius: 12px;
}
QLabel {
    color: #cdd6f4;
}
QSlider::groove:horizontal {
    border: 1px solid #45475a;
    height: 4px;
    background: #313244;
    border-radius: 2px;
}
QSlider::handle:horizontal {
    background: #f9e2af;
    border: none;
    width: 12px;
    height: 12px;
    margin: -4px 0;
    border-radius: 6px;
}
QPushButton {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 3px 6px;
}
QPushButton:hover {
    background-color: #45475a;
}
"""

class MiniOverlayWidget(QWidget):
    def __init__(self, font_family: str, alarm_tab, on_restore_cb, parent=None):
        # Use Window + FramelessWindowHint + WindowStaysOnTopHint for X11/Wayland compatibility
        super().__init__(parent, Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.font_family = font_family
        self.alarm_tab = alarm_tab
        self.on_restore_cb = on_restore_cb
        
        self.offset = None
        self.setObjectName("mini_window")
        self.setFixedSize(290, 130)
        self.setStyleSheet(MINI_THEME)
        
        self.setup_ui()
        self.install_drag_filters()
        self.position_at_top_right()

    def position_at_top_right(self):
        screen = QGuiApplication.primaryScreen()
        if screen:
            geo = screen.availableGeometry()
            self.move(geo.width() - self.width() - 30, geo.top() + 40)

    def install_drag_filters(self):
        self.installEventFilter(self)
        for child in self.findChildren(QWidget):
            if not isinstance(child, (QPushButton, QSlider)):
                child.installEventFilter(self)

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(4)
        
        # Header Row: Task Title + Sun Opacity Btn + Expand Btn
        header_layout = QHBoxLayout()
        header_layout.setSpacing(4)
        
        self.title_label = QLabel("Focus Mode", self)
        self.title_label.setFont(QFont(self.font_family, 10, QFont.Weight.Bold))
        self.title_label.setStyleSheet("color: #a6adc8;")
        header_layout.addWidget(self.title_label, stretch=1)
        
        # Sun Opacity Toggle Button
        self.sun_btn = QPushButton(self)
        self.sun_btn.setIcon(QIcon(os.path.join(ASSETS_DIR, "icon_sun.svg")))
        self.sun_btn.setToolTip("Toggle Opacity Slider")
        self.sun_btn.setFixedSize(26, 26)
        self.sun_btn.clicked.connect(self.toggle_opacity_slider)
        header_layout.addWidget(self.sun_btn)
        
        # Expand / Restore Button
        self.expand_btn = QPushButton(self)
        self.expand_btn.setIcon(QIcon(os.path.join(ASSETS_DIR, "icon_expand.svg")))
        self.expand_btn.setToolTip("Expand Main Window")
        self.expand_btn.setFixedSize(26, 26)
        self.expand_btn.clicked.connect(self.on_restore_cb)
        header_layout.addWidget(self.expand_btn)
        
        layout.addLayout(header_layout)
        
        # Middle Row: Countdown Timer Display
        self.countdown_label = QLabel("00:00", self)
        self.countdown_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.countdown_label.setFont(QFont(self.font_family, 26, QFont.Weight.Bold))
        self.countdown_label.setStyleSheet("color: #89b4fa;")
        layout.addWidget(self.countdown_label)
        
        # Opacity Slider Row (Hidden by default)
        self.slider_row = QWidget(self)
        slider_layout = QHBoxLayout(self.slider_row)
        slider_layout.setContentsMargins(0, 0, 0, 0)
        
        sun_icon_label = QLabel(self.slider_row)
        sun_icon_label.setPixmap(QIcon(os.path.join(ASSETS_DIR, "icon_sun.svg")).pixmap(14, 14))
        slider_layout.addWidget(sun_icon_label)
        
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal, self.slider_row)
        self.opacity_slider.setRange(35, 100) # Minimum 35% opacity so overlay is always visible
        self.opacity_slider.setValue(100)
        self.opacity_slider.setToolTip("Window Opacity (Min 35%)")
        self.opacity_slider.valueChanged.connect(self.update_opacity)
        slider_layout.addWidget(self.opacity_slider)
        
        self.slider_row.setVisible(False)
        layout.addWidget(self.slider_row)

        # Action Row: Pause/Resume Button
        self.bottom_row = QHBoxLayout()
        
        self.pause_btn = QPushButton("Pause", self)
        self.pause_btn.setFont(QFont(self.font_family, 10, QFont.Weight.Bold))
        self.pause_btn.setIcon(QIcon(os.path.join(ASSETS_DIR, "icon_pause.svg")))
        self.pause_btn.setStyleSheet("background-color: #f9e2af; color: #11111b;")
        self.pause_btn.clicked.connect(self.alarm_tab.toggle_pause)
        self.bottom_row.addWidget(self.pause_btn)
        
        layout.addLayout(self.bottom_row)

    def toggle_opacity_slider(self):
        is_visible = self.slider_row.isVisible()
        self.slider_row.setVisible(not is_visible)
        if not is_visible:
            self.setFixedSize(290, 155)
        else:
            self.setFixedSize(290, 130)

    def update_opacity(self, value: int):
        opacity = max(0.35, min(1.0, value / 100.0))
        self.setWindowOpacity(opacity)

    def update_state(self, time_text: str, task_title: str, is_paused: bool):
        self.countdown_label.setText(time_text)
        if task_title:
            display_title = task_title if len(task_title) <= 22 else task_title[:20] + "..."
            self.title_label.setText(display_title)
        else:
            self.title_label.setText("Focus Mode")
            
        if is_paused:
            self.pause_btn.setText("Resume")
            self.pause_btn.setIcon(QIcon(os.path.join(ASSETS_DIR, "icon_play.svg")))
            self.pause_btn.setStyleSheet("background-color: #a6e3a1; color: #11111b; font-weight: bold;")
        else:
            self.pause_btn.setText("Pause")
            self.pause_btn.setIcon(QIcon(os.path.join(ASSETS_DIR, "icon_pause.svg")))
            self.pause_btn.setStyleSheet("background-color: #f9e2af; color: #11111b; font-weight: bold;")

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.MouseButtonPress:
            if event.button() == Qt.MouseButton.LeftButton:
                self.offset = QCursor.pos() - self.pos()
                return False
        elif event.type() == QEvent.Type.MouseMove:
            if event.buttons() == Qt.MouseButton.LeftButton and self.offset is not None:
                self.move(QCursor.pos() - self.offset)
                return True
        elif event.type() == QEvent.Type.MouseButtonRelease:
            self.offset = None
            return False
        return super().eventFilter(obj, event)
