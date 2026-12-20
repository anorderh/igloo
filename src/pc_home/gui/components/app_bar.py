from PyQt6.QtCore import QSize, Qt, pyqtSignal
from PyQt6.QtWidgets import QHBoxLayout, QToolButton, QWidget

from pc_home.gui.theme import icon
from .app_bar_header import AppBarHeader


class AppBar(QWidget):
    create_requested = pyqtSignal()
    settings_requested = pyqtSignal()

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("appBar")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        self.setFixedHeight(72)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 8, 16, 8)
        layout.setSpacing(10)
        self.header = AppBarHeader()
        layout.addWidget(self.header)
        layout.addStretch()

        self.create_button = self._action_button("create", "Create")
        self.settings_button = self._action_button("settings", "Settings")
        self.create_button.setObjectName("primary")
        self.create_button.clicked.connect(self.create_requested)
        self.settings_button.clicked.connect(self.settings_requested)
        layout.addWidget(self.create_button)
        layout.addWidget(self.settings_button)

    @staticmethod
    def _action_button(symbol: str, label: str) -> QToolButton:
        button = QToolButton()
        button.setIcon(icon(symbol))
        button.setIconSize(QSize(18, 18))
        button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        button.setText(label)
        button.setToolTip(label)
        button.setAccessibleName(label)
        button.setFixedHeight(36)
        return button
