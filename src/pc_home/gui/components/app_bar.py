from html import escape

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QScrollArea, QToolButton, QWidget,
)

from pc_home.db.entities import Shortcut


class AppBar(QWidget):
    navigate_requested = pyqtSignal(object)  # Folder ID, or None for Home.
    create_requested = pyqtSignal()
    settings_requested = pyqtSignal()

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setFixedHeight(48)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 4, 12, 4)

        self.breadcrumbs = QLabel()
        self.breadcrumbs.setTextFormat(Qt.TextFormat.RichText)
        self.breadcrumbs.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        self.breadcrumbs.linkActivated.connect(self._navigate)

        # Long paths can scroll without pushing the actions off screen.
        scroll = QScrollArea()
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        scroll.setWidget(self.breadcrumbs)
        bar = scroll.horizontalScrollBar()
        bar.rangeChanged.connect(lambda low, high: bar.setValue(high))
        layout.addWidget(scroll, 1)

        self.create_button = self._action_button("+", "Create shortcut or folder")
        self.settings_button = self._action_button("⚙", "Settings")
        self.create_button.clicked.connect(self.create_requested)
        self.settings_button.clicked.connect(self.settings_requested)
        layout.addWidget(self.create_button)
        layout.addWidget(self.settings_button)

    @staticmethod
    def _action_button(symbol: str, label: str) -> QToolButton:
        button = QToolButton()
        button.setText(symbol)
        button.setToolTip(label)
        button.setAccessibleName(label)
        button.setFixedSize(36, 36)
        button.setEnabled(False)
        return button

    def set_path(self, folders: list[Shortcut]) -> None:
        parts = [("home", "Home")] + [(str(f.id), escape(f.label)) for f in folders]
        links = [f'<a href="{key}">{label}</a>' for key, label in parts[:-1]]
        self.breadcrumbs.setText("  ›  ".join([*links, parts[-1][1]]))
        self.breadcrumbs.adjustSize()

    def _navigate(self, key: str) -> None:
        self.navigate_requested.emit(None if key == "home" else int(key))
