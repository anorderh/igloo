from PyQt6.QtWidgets import QVBoxLayout, QWidget

from .breadcrumb import Breadcrumb
from .shortcut_grid import ShortcutGrid


class AppContainer(QWidget):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.breadcrumb = Breadcrumb()
        self.grid = ShortcutGrid()
        layout.addWidget(self.breadcrumb)
        layout.addWidget(self.grid, 1)
