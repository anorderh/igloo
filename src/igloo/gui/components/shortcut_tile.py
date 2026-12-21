from math import ceil

from PyQt6.QtCore import QPointF, QRect, QSize, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QIcon, QTextLayout, QTextOption
from PyQt6.QtWidgets import QMenu, QStyle, QStyleOptionToolButton, QStylePainter, QToolButton, QWidget

from igloo.db.entities import Shortcut
from igloo.gui.icon_library import resolve_icon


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

    def __init__(self, shortcut: Shortcut, parent: QWidget, size: str = "medium",
                 label_overflow: str = "ellipsis"):
        super().__init__(parent)
        self.shortcut = shortcut
        self._held = False
        self._hold = QTimer(self, singleShot=True, interval=400)
        self._hold.timeout.connect(self._start_drag)
        self._wrap = label_overflow == "wrap"
        width, height, icon_size = self.SIZES[size]
        self.setFixedSize(width, height)
        self.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        self.setObjectName("shortcutTile")
        self.setIconSize(QSize(icon_size, icon_size))
        self.setIcon(resolve_icon(shortcut.icon_path, shortcut.type))
        self.setAccessibleName(shortcut.label)
        self.setToolTip(shortcut.label)
        self.ensurePolished()
        if self._wrap:
            self._label = self.layout_label(shortcut.label, size, self.font())
            self.setFixedHeight(self.wrapped_height(size, self._label))
            return
        label = self.fontMetrics().elidedText(
            shortcut.label, Qt.TextElideMode.ElideRight, width - 22
        )
        self.setText(label.replace("&", "&&"))

    @classmethod
    def wrapped_height(cls, size: str, layout: QTextLayout) -> int:
        _, minimum, side = cls.SIZES[size]
        # Icon top inset, label gap and bottom inset total 20 pixels.
        return max(minimum, side + 20 + ceil(layout.boundingRect().height()))

    @classmethod
    def layout_label(cls, text: str, size: str, font: QFont) -> QTextLayout:
        width = cls.SIZES[size][0] - 22
        options = QTextOption(Qt.AlignmentFlag.AlignHCenter)
        options.setWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
        layout = QTextLayout(text, font)
        layout.setTextOption(options)
        layout.beginLayout()
        y = 0.0
        while True:
            line = layout.createLine()
            if not line.isValid():
                break
            line.setLineWidth(width)
            line.setPosition(QPointF(0, y))
            y += line.height()
        layout.endLayout()
        return layout

    def paintEvent(self, event):
        if not self._wrap:
            return super().paintEvent(event)

        # Keep the native button states while drawing the label below the icon.
        option = QStyleOptionToolButton()
        self.initStyleOption(option)
        option.icon = QIcon()
        painter = QStylePainter(self)
        painter.drawComplexControl(QStyle.ComplexControl.CC_ToolButton, option)
        side = self.iconSize().width()
        self.icon().paint(painter, QRect((self.width() - side) // 2, 8, side, side))
        painter.setPen(self.palette().buttonText().color())
        self._label.draw(painter, QPointF(11, side + 12))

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
