from html import escape

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QScrollArea, QWidget,
)

from pc_home.db.entities import Shortcut
from pc_home.gui.theme import icon


class Breadcrumb(QWidget):
    navigate_requested = pyqtSignal(object)  # Folder ID, or None for Home.

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("breadcrumb")
        self.setFixedHeight(48)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 4, 16, 4)
        layout.setSpacing(10)
        folder = QLabel()
        folder.setPixmap(icon("folder").pixmap(24, 24))
        layout.addWidget(folder)

        self.label = QLabel()
        self.label.setObjectName("breadcrumbs")
        self.label.setTextFormat(Qt.TextFormat.RichText)
        self.label.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        self.label.linkActivated.connect(self._navigate)
        self.label.linkHovered.connect(self._link_hovered)

        # Keep the current folder visible at the end of long paths.
        scroll = QScrollArea()
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        scroll.setWidget(self.label)
        bar = scroll.horizontalScrollBar()
        bar.rangeChanged.connect(lambda low, high: bar.setValue(high))
        layout.addWidget(scroll, 1)

    def set_path(self, folders: list[Shortcut]) -> None:
        parts = [("home", "Home")] + [(str(f.id), escape(f.label)) for f in folders]
        links = [f'<a href="{key}" style="color:#91b7ff;text-decoration:none">{label}</a>' for key, label in parts[:-1]]
        self.label.setText("  ›  ".join([*links, parts[-1][1]]))
        self.label.adjustSize()

    def _navigate(self, key: str) -> None:
        self.navigate_requested.emit(None if key == "home" else int(key))

    def _link_hovered(self, link: str) -> None:
        if link:
            self.label.setCursor(Qt.CursorShape.PointingHandCursor)
        else:
            self.label.unsetCursor()
