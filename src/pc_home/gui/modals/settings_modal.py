from PyQt6.QtWidgets import QComboBox, QDialog, QDialogButtonBox, QFormLayout, QMessageBox
from yaml import YAMLError

from pc_home.app.shortcuts import ShortcutManager


class SettingsModal(QDialog):
    def __init__(self, parent, manager: ShortcutManager):
        super().__init__(parent)
        self.config = manager.config
        self.setWindowTitle("Settings")
        self.setMinimumWidth(360)
        layout = QFormLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(18)
        self.folder = QComboBox()
        self.folder.addItem("/")
        self.folder.addItems([folder.path for folder in manager.folders()])
        self.folder.setCurrentText(self.config.starting_path.rstrip("/") or "/")
        layout.addRow("Startup folder", self.folder)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save |
                                   QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def accept(self):
        try:
            self.config.save_starting_path(self.folder.currentText())
        except (OSError, ValueError, YAMLError) as error:
            QMessageBox.warning(self, "Could not save settings", str(error))
            return
        super().accept()
