from PyQt6.QtCore import QSize, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtWidgets import QMenu, QStyle, QToolButton, QWidget

from pc_home.db.entities import Shortcut, ShortcutType
from pc_home.pathes import ASSETS_DIR


class ShortcutTile(QToolButton):
    activated = pyqtSignal(object)
    drag_requested = pyqtSignal(object)
    edit_requested = pyqtSignal(object)
    delete_requested = pyqtSignal(object)
    WIDTH = 128
    HEIGHT = 96

    def __init__(self, shortcut: Shortcut, parent: QWidget):
        super().__init__(parent)
        self.shortcut = shortcut
        self._held = False
        self._hold = QTimer(self, singleShot=True, interval=400)
        self._hold.timeout.connect(self._start_drag)
        self.setFixedSize(self.WIDTH, self.HEIGHT)
        self.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        self.setAutoRaise(True)
        self.setIconSize(QSize(56, 56))
        self.setIcon(self._load_icon())
        self.setAccessibleName(shortcut.label)
        self.setToolTip(shortcut.label)
        label = self.fontMetrics().elidedText(
            shortcut.label, Qt.TextElideMode.ElideRight, self.WIDTH - 16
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

        standard = QStyle.StandardPixmap
        if self.shortcut.type == ShortcutType.FOLDER:
            return self.style().standardIcon(standard.SP_DirIcon)
        return self.style().standardIcon(standard.SP_FileIcon)

    def contextMenuEvent(self, event) -> None:
        menu = QMenu(self)
        edit = menu.addAction("Edit")
        delete = menu.addAction("Delete")
        chosen = menu.exec(event.globalPos())
        menu.deleteLater()
        if chosen == edit:
            self.edit_requested.emit(self.shortcut)
        elif chosen == delete:
            self.delete_requested.emit(self.shortcut)
