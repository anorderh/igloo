from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from pc_home.gui.theme import STYLES


class AppBarHeader(QWidget):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        self.logo = QLabel()
        self.logo.setPixmap(QIcon(str(STYLES / "igloo.webp")).pixmap(60, 60))
        layout.addWidget(self.logo)

        text = QVBoxLayout()
        text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        text.setSpacing(0)
        title = QLabel("Igloo")
        title.setObjectName("appTitle")
        title.setIndent(0)
        subtitle = QLabel("Linux shortcut manager")
        subtitle.setObjectName("appSubtitle")
        subtitle.setIndent(0)
        text.addWidget(title)
        text.addWidget(subtitle)
        layout.addLayout(text)
