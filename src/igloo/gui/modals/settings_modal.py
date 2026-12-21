from PyQt6.QtWidgets import QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFormLayout, QMessageBox
from yaml import YAMLError

from igloo.app.config import LABEL_OVERFLOW_OPTIONS, TILE_SIZES
from igloo.app.shortcuts import ShortcutManager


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
        self.tile_size = QComboBox()
        for size in TILE_SIZES:
            self.tile_size.addItem(size.capitalize(), size)
        self.tile_size.setCurrentIndex(self.tile_size.findData(self.config.tile_size))
        layout.addRow("Tile size", self.tile_size)
        self.label_overflow = QComboBox()
        for mode in LABEL_OVERFLOW_OPTIONS:
            self.label_overflow.addItem(mode.capitalize(), mode)
        self.label_overflow.setCurrentIndex(self.label_overflow.findData(self.config.label_overflow))
        layout.addRow("Label overflow", self.label_overflow)
        self.autostart = QCheckBox("Start Igloo at login")
        self.autostart.setChecked(self.config.is_autostart_enabled())
        layout.addRow("Autostart", self.autostart)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save |
                                   QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def accept(self):
        try:
            enabled = self.autostart.isChecked()
            if enabled != self.config.is_autostart_enabled():
                self.config.set_autostart(enabled)
            self.config.save_settings(
                self.folder.currentText(), self.tile_size.currentData(), self.label_overflow.currentData()
            )
        except (OSError, ValueError, YAMLError) as error:
            QMessageBox.warning(self, "Could not save settings", str(error))
            return
        super().accept()
