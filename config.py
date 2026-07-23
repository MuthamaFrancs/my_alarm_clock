import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TASKS_FILE = os.path.join(BASE_DIR, "tasks.json")
AUDIO_FILE = os.path.join(BASE_DIR, "assets", "samsung.mp3")
FONT_FILE = os.path.join(BASE_DIR, "ComicNeue-Bold.ttf")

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
QTabWidget::pane {
    border: 1px solid #45475a;
    border-radius: 8px;
    background-color: #1e1e2e;
    top: -1px;
}
QTabBar::tab {
    background-color: #313244;
    color: #a6adc8;
    padding: 10px 16px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    border: 1px solid #45475a;
    border-bottom: none;
    margin-right: 4px;
    font-weight: bold;
}
QTabBar::tab:selected {
    background-color: #45475a;
    color: #89b4fa;
    border-bottom: 2px solid #89b4fa;
}
QTabBar::tab:hover {
    background-color: #45475a;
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
QTimeEdit, QLineEdit, QComboBox {
    background-color: #313244;
    color: #cdd6f4;
    border: 2px solid #45475a;
    border-radius: 8px;
    padding: 6px;
    font-family: "Comic Neue", "Comic Sans MS", cursive, sans-serif;
}
QComboBox::drop-down {
    border: none;
}
QListWidget {
    background-color: #313244;
    color: #cdd6f4;
    border: 2px solid #45475a;
    border-radius: 8px;
    padding: 6px;
}
QListWidget::item {
    padding: 6px;
    border-bottom: 1px solid #45475a;
}
QListWidget::item:selected {
    background-color: #45475a;
    color: #89b4fa;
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
