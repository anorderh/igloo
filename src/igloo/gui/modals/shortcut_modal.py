from uuid import uuid4

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout, QHBoxLayout,
    QLabel, QLineEdit, QMessageBox, QPlainTextEdit, QPushButton, QVBoxLayout,
)
from sqlalchemy.exc import SQLAlchemyError
from yaml import YAMLError

from igloo.app.shortcuts import ShortcutManager, within
from igloo.db.entities import Shortcut, ShortcutType
from igloo.pathes import ASSETS_DIR
from igloo.gui.icon_library import resolve_icon
from igloo.gui.modals.icon_picker import IconPickerDialog


class ShortcutModal(QDialog):
    def __init__(self, parent, manager: ShortcutManager, folder_id: int | None,
                 item: Shortcut | None = None):
        super().__init__(parent)
        self.manager = manager
        self.item = item
        self.setWindowTitle("Edit item" if item else "Create shortcut or folder")
        self.setMinimumWidth(540)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(18)
        body = QHBoxLayout()
        body.setSpacing(20)
        layout.addLayout(body)
        icons = QVBoxLayout()
        body.addLayout(icons)
        self.preview = QLabel()
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icons.addWidget(self.preview)
        library = QPushButton("Choose icon…")
        library.clicked.connect(self._choose_icon)
        icons.addWidget(library)
        choose = QPushButton("Upload image…")
        choose.clicked.connect(self._choose_image)
        icons.addWidget(choose)
        reset = QPushButton("Use default")
        reset.clicked.connect(self._reset_icon)
        icons.addWidget(reset)
        icons.addStretch()

        form = QFormLayout()
        form.setSpacing(12)
        body.addLayout(form, 1)
        self.label = QLineEdit(item.label if item else "")
        self.kind = QComboBox()
        self.kind.addItems(["Shortcut", "Folder"])
        self.kind.setCurrentIndex(int(bool(item and item.type == ShortcutType.FOLDER)))
        if item:
            self.folder = QComboBox()
            self.folder.addItem("/", None)
            for folder in manager.folders():
                if not within(folder.path, item.path):
                    self.folder.addItem(folder.path, folder.id)
                    if folder.id == item.parent_shortcut_id:
                        self.folder.setCurrentIndex(self.folder.count() - 1)
        self.folder_id = folder_id
        self.command = QPlainTextEdit()
        self.command.setMaximumHeight(100)
        if item and item.cmd:
            self.command.setPlainText(item.cmd)
        form.addRow("Label", self.label)
        form.addRow("Type", self.kind)
        if item:
            form.addRow("Parent folder", self.folder)
        form.addRow("Bash command", self.command)
        self.command_label = form.labelForField(self.command)
        self.icon_path = item.icon_path if item else None
        self.image = QPixmap()
        self.kind.currentIndexChanged.connect(self._update_fields)
        self._update_fields()

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save |
                                   QDialogButtonBox.StandardButton.Cancel)
        if not item:
            buttons.button(QDialogButtonBox.StandardButton.Save).setText("Create")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.label.setFocus()

    def _update_fields(self):
        folder = self.kind.currentIndex() == 1
        self.command.setVisible(not folder)
        self.command_label.setVisible(not folder)
        image = self.image
        if image.isNull():
            kind = ShortcutType.FOLDER if folder else ShortcutType.SHORTCUT
            image = resolve_icon(self.icon_path, kind).pixmap(72, 72)
        self.preview.setPixmap(image.scaled(
            72, 72, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
        ))

    def _choose_icon(self):
        picker = IconPickerDialog(self, self.icon_path if self.image.isNull() else None)
        if picker.exec() and picker.reference:
            self.image = QPixmap()
            self.icon_path = picker.reference
            self._update_fields()
        picker.deleteLater()

    def _choose_image(self):
        name, _ = QFileDialog.getOpenFileName(self, "Choose image")
        if name:
            image = QPixmap(name)
            if image.isNull():
                QMessageBox.warning(self, "Invalid image", "Choose a readable image file.")
                return
            self.image = image
            self._update_fields()

    def _reset_icon(self):
        self.icon_path = None
        self.image = QPixmap()
        self._update_fields()

    def accept(self):
        icon = self.icon_path
        created = None
        try:
            if not self.image.isNull():
                ASSETS_DIR.mkdir(parents=True, exist_ok=True)
                icon = f"{uuid4().hex}.png"
                created = ASSETS_DIR / icon
                if not self.image.save(str(created)):
                    raise OSError("Could not save the icon.")
            self.manager.save(
                self.item.id if self.item else None,
                self.folder.currentData() if self.item else self.folder_id,
                self.label.text(),
                ShortcutType.FOLDER if self.kind.currentIndex() else ShortcutType.SHORTCUT,
                self.command.toPlainText(), icon,
            )
        except (OSError, ValueError, SQLAlchemyError, YAMLError) as error:
            if created and created.exists():
                created.unlink(missing_ok=True)
            QMessageBox.warning(self, "Could not save", str(error))
            return
        super().accept()
