import os
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QComboBox, QPushButton, QGroupBox, 
                             QListWidget, QListWidgetItem, QMessageBox, QInputDialog)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QIcon
from models import TaskManager

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

class TasksTab(QWidget):
    def __init__(self, font_family: str, task_manager: TaskManager, on_start_focus_cb, parent=None):
        super().__init__(parent)
        self.font_family = font_family
        self.task_manager = task_manager
        self.on_start_focus_cb = on_start_focus_cb
        
        self.setup_ui()
        self.render_tasks()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        
        # Header / Title
        header = QLabel("Objectives & Priorities", self)
        header.setFont(QFont(self.font_family, 16, QFont.Weight.Bold))
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header)
        
        # Add Task Input Form
        input_box = QGroupBox("Add New Goal", self)
        input_box.setFont(QFont(self.font_family, 11, QFont.Weight.Bold))
        input_layout = QHBoxLayout(input_box)
        
        self.task_input = QLineEdit(self)
        self.task_input.setPlaceholderText("Enter goal or task...")
        self.task_input.setFont(QFont(self.font_family, 11))
        self.task_input.returnPressed.connect(self.add_task)
        input_layout.addWidget(self.task_input, stretch=3)
        
        self.duration_combo = QComboBox(self)
        self.duration_combo.setFont(QFont(self.font_family, 11))
        self.duration_combo.addItems(["25 min", "45 min", "60 min", "15 min", "90 min", "5 min"])
        input_layout.addWidget(self.duration_combo, stretch=1)
        
        add_btn = QPushButton("Add Goal", self)
        add_btn.setFont(QFont(self.font_family, 11, QFont.Weight.Bold))
        add_btn.setIcon(QIcon(os.path.join(ASSETS_DIR, "icon_add.svg")))
        add_btn.setStyleSheet("background-color: #a6e3a1; color: #11111b;")
        add_btn.clicked.connect(self.add_task)
        input_layout.addWidget(add_btn, stretch=1)
        
        layout.addWidget(input_box)
        
        # Progress Indicator
        self.progress_label = QLabel("0 of 0 goals completed today", self)
        self.progress_label.setFont(QFont(self.font_family, 11, QFont.Weight.Bold))
        self.progress_label.setStyleSheet("color: #89b4fa;")
        layout.addWidget(self.progress_label)
        
        # Tasks List
        self.task_list = QListWidget(self)
        self.task_list.setFont(QFont(self.font_family, 11))
        self.task_list.itemChanged.connect(self.on_task_item_changed)
        layout.addWidget(self.task_list)
        
        # Action Buttons Row
        actions_layout = QHBoxLayout()
        
        self.start_task_btn = QPushButton("Start Focus Alarm for Task", self)
        self.start_task_btn.setFont(QFont(self.font_family, 11, QFont.Weight.Bold))
        self.start_task_btn.setIcon(QIcon(os.path.join(ASSETS_DIR, "icon_focus.svg")))
        self.start_task_btn.setStyleSheet("background-color: #89b4fa; color: #11111b;")
        self.start_task_btn.clicked.connect(self.start_task_focus)
        actions_layout.addWidget(self.start_task_btn)
        
        clear_btn = QPushButton("Clear Completed", self)
        clear_btn.setFont(QFont(self.font_family, 11))
        clear_btn.setIcon(QIcon(os.path.join(ASSETS_DIR, "icon_clear.svg")))
        clear_btn.clicked.connect(self.clear_completed_tasks)
        actions_layout.addWidget(clear_btn)
        
        delete_btn = QPushButton("Delete", self)
        delete_btn.setFont(QFont(self.font_family, 11))
        delete_btn.setIcon(QIcon(os.path.join(ASSETS_DIR, "icon_trash.svg")))
        delete_btn.setStyleSheet("background-color: #f38ba8; color: #11111b;")
        delete_btn.clicked.connect(self.delete_selected_task)
        actions_layout.addWidget(delete_btn)
        
        layout.addLayout(actions_layout)

    def add_task(self):
        text = self.task_input.text().strip()
        if not text:
            return
        
        duration_str = self.duration_combo.currentText()
        duration_mins = int(duration_str.split()[0])
        
        self.task_manager.add_task(text, duration_mins)
        self.task_input.clear()
        self.render_tasks()

    def render_tasks(self):
        self.task_list.blockSignals(True)
        self.task_list.clear()
        
        for idx, task in enumerate(self.task_manager.tasks):
            display_text = f"[{task['duration']}m] {task['text']}"
            item = QListWidgetItem(display_text)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            
            if task.get("completed", False):
                item.setCheckState(Qt.CheckState.Checked)
                item.setForeground(Qt.GlobalColor.gray)
            else:
                item.setCheckState(Qt.CheckState.Unchecked)
                
            item.setData(Qt.ItemDataRole.UserRole, idx)
            self.task_list.addItem(item)
            
        self.task_list.blockSignals(False)
        completed, total = self.task_manager.get_progress()
        self.progress_label.setText(f"{completed} of {total} goals completed today")

    def on_task_item_changed(self, item: QListWidgetItem):
        idx = item.data(Qt.ItemDataRole.UserRole)
        if idx is not None and 0 <= idx < len(self.task_manager.tasks):
            task = self.task_manager.tasks[idx]
            is_checked = (item.checkState() == Qt.CheckState.Checked)
            
            if is_checked and not task.get("session_completed", False):
                QMessageBox.warning(
                    self,
                    "Task Not Completed",
                    f"You cannot mark '{task['text']}' as completed because you have not completed its full designated time session of {task['duration']} minutes."
                )
                self.render_tasks()
                return
                
            self.task_manager.toggle_task(idx, is_checked)
            self.render_tasks()

    def start_task_focus(self):
        current_item = self.task_list.currentItem()
        selected_task = None

        if current_item:
            idx = current_item.data(Qt.ItemDataRole.UserRole)
            if idx is not None and idx < len(self.task_manager.tasks):
                selected_task = self.task_manager.tasks[idx]

        if not selected_task:
            incomplete_tasks = [t for t in self.task_manager.tasks if not t.get("completed", False)]
            if not incomplete_tasks:
                if not self.task_manager.tasks:
                    QMessageBox.information(self, "No Goals", "Please add a goal first!")
                else:
                    QMessageBox.information(self, "All Completed", "All goals are completed! Add a new goal to start focus.")
                return

            items = [f"[{t['duration']}m] {t['text']}" for t in incomplete_tasks]
            item_str, ok = QInputDialog.getItem(self, "Select Goal to Focus On", "Which goal do you want to focus on?", items, 0, False)
            if ok and item_str:
                selected_idx = items.index(item_str)
                selected_task = incomplete_tasks[selected_idx]
            else:
                return
        if selected_task:
            mins = selected_task["duration"]
            title = selected_task["text"]
            self.on_start_focus_cb(mins, title, selected_task)
    def clear_completed_tasks(self):
        self.task_manager.clear_completed()
        self.render_tasks()

    def delete_selected_task(self):
        current_item = self.task_list.currentItem()
        if not current_item:
            return
            
        idx = current_item.data(Qt.ItemDataRole.UserRole)
        if idx is not None:
            self.task_manager.delete_task(idx)
            self.render_tasks()
