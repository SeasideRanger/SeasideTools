METADATA = {
    "Name": "GismoBasher",
    "Version": "26.12.0",
    "Category": "Hedgehog Engine 2/Gismo",
    "Description": "Creates multiple Gismo JSON files from templates for processing in KnuxTools",
    "Creators": ["SeasideRanger"],
    "Contributors": ["Skyth", "Knuxfan24"],
}

import json
import logging
import shutil
import subprocess
import sys
from pathlib import Path

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QGridLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QWidget,
)

logging.basicConfig(
    level=logging.DEBUG,
    format='%(name)s [%(levelname)s]: %(message)s'
)
log = logging.getLogger(METADATA["Name"])

DIR_BASE = Path(__file__).resolve().parent
DIR_TEMPLATE = DIR_BASE.joinpath('templates')
DIR_CONFIG = DIR_BASE.joinpath('config.json')

class GismoBasher(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("GismoBasher")
        self.setStyleSheet("font-size: 12pt;")

        self.config_load()
        self.toolbar_draw()
        self.widget_size_policy()

    def widget_size_policy(self) -> None:
        for widget in self.findChildren(QWidget):
            widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def toolbar_draw(self) -> None: 
        self.model_button = QPushButton("Select Model")
        self.model_button.clicked.connect(self.model_select)

        self.template_list = QComboBox()
        self.template_list_load()
        self.template_reload_button = QPushButton("Reload")
        self.template_reload_button.clicked.connect(self.template_list_load)

        self.tool_path_line = QLineEdit(self.exe_path, placeholderText='Click "Browse" to select an executable')
        self.tool_path_line.setReadOnly(True)
        self.tool_path_browse_button = QPushButton("Browse")
        self.tool_path_browse_button.clicked.connect(self.tool_path_browse)
        
        self.toolbar = QGridLayout()
        self.toolbar.addWidget(self.model_button, 0, 0)
        self.toolbar.addWidget(QLabel("Select Template:"), 0, 1)
        self.toolbar.addWidget(self.template_list, 0, 2)
        self.toolbar.addWidget(self.template_reload_button, 0, 3)
        self.toolbar.addWidget(QLabel("Path to KnuxTools:"), 1, 0)
        self.toolbar.addWidget(self.tool_path_line, 1, 1, 1, 2)
        self.toolbar.addWidget(self.tool_path_browse_button, 1, 3)

        self.setLayout(self.toolbar)

    def tool_path_browse(self) -> None:
        tool_path, _ = QFileDialog.getOpenFileName(self, "Select KnuxTools executable", str(DIR_BASE), filter=("*.exe"))
        self.tool_path_line.setText(tool_path)
        self.exe_path = tool_path
        self.config_save()

    def config_load(self) -> None:
        self.config = QSettings()
        self.exe_path: str
        if DIR_CONFIG.is_file():
            with open(DIR_CONFIG, 'r') as file:
                config_data = json.load(file)
                self.exe_path = str(Path(config_data.get("exe_path", "")))
        else:
            log.error('Config file is missing. Writing an empty config file.')
            self.config_save()

    def config_save(self) -> None:
        self.config.setValue("exe_path", self.exe_path)
        with open(DIR_CONFIG, 'w') as file:
            json.dump({
                "exe_path": self.exe_path
            }, file, indent=2)

    def template_list_load(self) -> None:
        self.template_list.clear()
        for template in DIR_TEMPLATE.iterdir():
            if template.suffix == '.json':
                template_list_draw = template.stem.replace('.hedgehog.gismo_rangers','')
                self.template_list.addItem(template_list_draw, template)
        if self.template_list.count():
            self.template_list.setCurrentIndex(0)

    def model_select(self) -> None:
        model_paths, _ = QFileDialog.getOpenFileNames(self, "Select model files", str(DIR_BASE), filter="(*.model)")
        for model_path in model_paths:
            model_dir = Path(model_path).parent
            model_name = Path(model_path).stem
            model_json_out = model_dir.joinpath(f'{model_name}.hedgehog.gismo_rangers.json')

            template_index = self.template_list.currentIndex()
            template_index_selected = self.template_list.itemData(template_index)
            template_index_path = DIR_TEMPLATE.joinpath(template_index_selected)           
            shutil.copy2(template_index_path, model_json_out)

            with open(model_json_out, 'r') as file:
                placeholder_data_in = file.read()
            placeholder_data_out = placeholder_data_in.replace("[placeholder]", model_name)

            with open(model_json_out, 'w') as file:
                file.write(placeholder_data_out)

            self.model_json_process(model_json_out)

    def model_json_process(self, model_json_out) -> None:
        exe_path = Path(self.exe_path)
        if not exe_path.is_file():
            log.error('Invalid executable. Skipping.')
        else:
            exe_output = subprocess.run(
                [self.exe_path, model_json_out],
                capture_output=True,
                text=True,
                check=False
            )
            log.info(exe_output.stdout)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gismo_basher = GismoBasher()
    gismo_basher.show()
    sys.exit(app.exec())