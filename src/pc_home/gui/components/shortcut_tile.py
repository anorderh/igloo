from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtWidgets import QStyle, QToolButton, QWidget

from pc_home.db.entities import Shortcut, ShortcutType
from pc_home.pathes import ASSETS_DIR


class ShortcutTile(QToolButton):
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
