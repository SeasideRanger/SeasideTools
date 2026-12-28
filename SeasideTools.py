import ast
import functools
import logging
import subprocess
import sys
from pathlib import Path
from typing import Any

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QApplication,
    QGridLayout,
    QGroupBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTextEdit,
    QWidget,
)

TOOL_NAME: str = 'SeasideTools'
TOOL_VERSION: str = "26.12.0"
TOOL_TITLE: str = f"{TOOL_NAME} - {TOOL_VERSION}"

METADATA_DEFAULT: dict[str, Any] = {
    "Name": "Unknown",
    "Version": "Unknown",
    "Category": "Unknown",
    "Description": "Unknown",
    "Creators": "Unknown",
    "Contributors": "Unknown",
}

DIR_BASE = Path(__file__).resolve().parent
DIR_SCRIPT = DIR_BASE.joinpath('script')

logging.basicConfig(
    level=logging.DEBUG,
    format='%(name)s [%(levelname)s]: %(message)s'
)
log = logging.getLogger(__name__)

class Launcher(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(TOOL_TITLE)
        self.resize(854, 480)
        self.setStyleSheet("font-size: 12pt;")

        self.layout_main = QGridLayout(self)
        self.widget_scroll = QScrollArea()
        self.widget_log_box = QTextEdit()

        self.widget_scroll.setWidgetResizable(True)
        self.widget_scroll.setMinimumWidth(427)
        
        self.widget_log_box.setReadOnly(True)
        self.widget_log_box.setMinimumWidth(427)

        self.layout_main.addWidget(self.widget_scroll, 0, 0)
        self.layout_main.addWidget(self.widget_log_box, 0, 1)

        widget_scroll_widget = QWidget()
        layout_script = QGridLayout(widget_scroll_widget)
        self.widget_scroll.setWidget(widget_scroll_widget)

        self.script_panel_draw(layout_script)
        self.widget_size_policy()

    def script_panel_draw(self, layout_script: QGridLayout) -> None:
        script_data = self.script_data_build()

        for category_name, category_data in sorted(script_data["group_child"].items()):
            self.script_category_draw(category_name, category_data, layout_script)

    def script_data_build(self) -> dict[str, Any]:
        script_group: dict[str, Any] = {"group_parent": [], "group_child": {}}

        for script in sorted(DIR_SCRIPT.rglob('*.py')):
            metadata: dict[str, Any] = self.script_metadata_get(script)
            
            category_get: str = metadata.get('Category') or METADATA_DEFAULT["Category"]
            category_list: list[str] = [category.strip() for category in str(category_get).split('/')]
            if not category_list:
                category_list = [METADATA_DEFAULT["Category"]]

            current_level: dict[str, Any] = script_group
            for category_child in category_list:
                current_level = current_level["group_child"].setdefault(
                    category_child, {"group_parent": [], "group_child": {}}
                )
            
            current_level["group_parent"].append((script, metadata))
            
        return script_group

    def script_metadata_get(self, script: Path) -> dict[str, Any]:
        self.metadata = METADATA_DEFAULT.copy()
        tree = ast.parse(script.read_text())

        for node in tree.body:
            if not any(isinstance(target, ast.Name) and target.id == "METADATA" for target in node.targets):
                continue
            value = ast.literal_eval(node.value)
            if isinstance(value, dict):
                for key, item in value.items():
                    if isinstance(item, list):
                        value[key] = ", ".join(str(element) for element in item)
            self.metadata.update(value)
            break
        return self.metadata

    def script_category_draw(self, name: str, category_data: dict[str, Any], layout_parent: QGridLayout) -> None:
        row, column = 0, 0
        widget_group_box = QGroupBox(name)
        layout_group = QGridLayout(widget_group_box)
        layout_parent.addWidget(widget_group_box)

        if category_data["group_parent"]:
            for index, (script, metadata) in enumerate(category_data["group_parent"]):
                script_button_group = self.script_button_draw(script, metadata)

                layout_group.addWidget(script_button_group, row, column)
                column += 1
                if column >= 3:
                    column = 0
                    row += 1

        for sub_name, sub_data in sorted(category_data["group_child"].items()):
            self.script_category_draw(sub_name, sub_data, layout_group)

    def script_button_draw(self, script_path: Path, metadata: dict[str, Any]) -> QPushButton:
        script_button = QPushButton(str(metadata.get("Name") or METADATA_DEFAULT["Name"]))
        
        metadata_tooltip = (
            f"Version: {metadata.get('Version') or METADATA_DEFAULT['Version']}\n"
            f"Description: {metadata.get('Description') or METADATA_DEFAULT['Description']}\n"
            f"Creators: {metadata.get('Creators') or METADATA_DEFAULT['Creators']}\n"
            f"Contributors: {metadata.get('Contributors') or METADATA_DEFAULT['Contributors']}"
        )
        script_button.setToolTip(metadata_tooltip)
        script_button.clicked.connect(functools.partial(self.script_run, script_path))
        
        return script_button

    def script_run(self, script_path):
            if hasattr(self, "runner") and self.runner and self.runner.isRunning():
                self.runner.process_terminate()
                self.runner.terminate()
                self.runner.wait()
                self.widget_log_box.clear()

            self.widget_log_box.append(f"Running: {Path(script_path).stem}")
            self.runner = WorkerThread(script_path)
            self.runner.signal.connect(functools.partial(self.widget_log_box.append))
            self.runner.start()
    
    def widget_size_policy(self) -> None:
        for widget in self.findChildren(QWidget):
            widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)


class WorkerThread(QThread):
    signal = Signal(str)

    def __init__(self, script_path) -> None:
        super().__init__()
        self.script_path = script_path
        self.process = None

    def run(self) -> None:
        self.process = subprocess.Popen(
            [sys.executable, self.script_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            )

        for line in self.process.stdout:
            self.signal.emit(line.strip())

        self.process.wait()

    def process_terminate(self) -> None:
        if self.process and self.process.poll() is None:
            self.process.terminate()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    launcher = Launcher()
    launcher.show()
    sys.exit(app.exec())