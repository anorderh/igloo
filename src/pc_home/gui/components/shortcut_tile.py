from PyQt6.QtCore import QSize, Qt, pyqtSignal
from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtWidgets import QMenu, QStyle, QToolButton, QWidget

from pc_home.db.entities import Shortcut, ShortcutType
from pc_home.pathes import ASSETS_DIR


class ShortcutTile(QToolButton):
    edit_requested = pyqtSignal(object)
    delete_requested = pyqtSignal(object)
    WIDTH = 128
    HEIGHT = 96

    def __init__(self, shortcut: Shortcut, parent: QWidget):
        super().__init__(parent)
        self.shortcut = shortcut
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
