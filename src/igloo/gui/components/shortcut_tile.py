from PyQt6.QtCore import QSize, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtWidgets import QMenu, QToolButton, QWidget

from igloo.db.entities import Shortcut
from igloo.gui.theme import default_icon
from igloo.pathes import ASSETS_DIR


class ShortcutTile(QToolButton):
    activated = pyqtSignal(object)
    drag_requested = pyqtSignal(object)
    edit_requested = pyqtSignal(object)
    delete_requested = pyqtSignal(object)
    # Width, height and square icon size in logical pixels.
    SIZES = {
        "small": (104, 80, 40),
        "medium": (128, 96, 56),
        "large": (160, 120, 80),
    }

    def __init__(self, shortcut: Shortcut, parent: QWidget, size: str = "medium"):
        super().__init__(parent)
        self.shortcut = shortcut
        self._held = False
        self._hold = QTimer(self, singleShot=True, interval=400)
        self._hold.timeout.connect(self._start_drag)
        width, height, icon_size = self.SIZES[size]
        self.setFixedSize(width, height)
        self.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        self.setObjectName("shortcutTile")
        self.setIconSize(QSize(icon_size, icon_size))
        self.setIcon(self._load_icon())
        self.setAccessibleName(shortcut.label)
        self.setToolTip(shortcut.label)
        self.ensurePolished()
        label = self.fontMetrics().elidedText(
            shortcut.label, Qt.TextElideMode.ElideRight, width - 22
        )
        self.setText(label.replace("&", "&&"))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._held = False
            self._hold.start()
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._hold.stop()
            self.setDown(False)
            event.accept()
            self.activated.emit(self.shortcut)
            return
        super().mouseDoubleClickEvent(event)

    def _start_drag(self):
        if self.isVisible() and self.isDown():
            self._held = True
            self.setDown(False)
            self.drag_requested.emit(self)

    def mouseReleaseEvent(self, event):
        self._hold.stop()
        if self._held and event.button() == Qt.MouseButton.LeftButton:
            self.setDown(False)
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def _load_icon(self) -> QIcon:
        if self.shortcut.icon_path:
            image = QPixmap(str(ASSETS_DIR / self.shortcut.icon_path))
            if not image.isNull():
                return QIcon(image)

        return default_icon(self.shortcut.type)

    def contextMenuEvent(self, event) -> None:
        menu = QMenu(self)
        menu.setObjectName("shortcutMenu")
        edit = menu.addAction("Edit")
        delete = menu.addAction("Delete")
        chosen = menu.exec(event.globalPos())
        menu.deleteLater()
        if chosen == edit:
            self.edit_requested.emit(self.shortcut)
        elif chosen == delete:
            self.delete_requested.emit(self.shortcut)
