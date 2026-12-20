from collections.abc import Sequence

from PyQt6.QtCore import QMimeData, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QDrag, QResizeEvent
from PyQt6.QtWidgets import QLabel, QRubberBand, QToolButton, QWidget

from pc_home.db.entities import Shortcut
from .shortcut_tile import ShortcutTile


class ShortcutGrid(QWidget):
    activated = pyqtSignal(object)
    reorder_requested = pyqtSignal(int, int)
    edit_requested = pyqtSignal(object)
    delete_requested = pyqtSignal(object)
    GUTTER = 36
    CELL_WIDTH = ShortcutTile.WIDTH + 8
    CELL_HEIGHT = ShortcutTile.HEIGHT + 12

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setMinimumSize(2 * self.GUTTER + self.CELL_WIDTH, self.CELL_HEIGHT)
        self.shortcuts: list[Shortcut] = []
        self.tiles: list[ShortcutTile] = []
        self.page = 0
        self.columns = self.rows = 1
        self.empty = QLabel("No shortcuts", self)
        self.empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.previous = self._caret(Qt.ArrowType.LeftArrow, "Previous page", -1)
        self.next = self._caret(Qt.ArrowType.RightArrow, "Next page", 1)
        self.setAcceptDrops(True)
        self._target = QRubberBand(QRubberBand.Shape.Rectangle, self)
        self._turn = QTimer(self, singleShot=True, interval=600)
        self._turn.timeout.connect(self._turn_page)
        self._direction = 0

    def _caret(self, arrow: Qt.ArrowType, label: str, step: int) -> QToolButton:
        button = QToolButton(self)
        button.setArrowType(arrow)
        button.setAccessibleName(label)
        button.setToolTip(label)
        button.setAutoRaise(True)
        button.clicked.connect(lambda: self._change_page(step))
        return button

    @property
    def capacity(self) -> int:
        return self.columns * self.rows

    def set_shortcuts(self, shortcuts: Sequence[Shortcut], page: int = 0) -> None:
        self.shortcuts = list(shortcuts)
        last_page = max(0, (len(self.shortcuts) - 1) // self.capacity)
        self.page = max(0, min(page, last_page))
        self._render_page()

    def _change_page(self, step: int) -> None:
        target = self.page + step
        if 0 <= target * self.capacity < len(self.shortcuts):
            self.page = target
            self._render_page()

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        first = self.page * self.capacity
        old_capacity = self.capacity
        self.columns = max(1, (self.width() - 2 * self.GUTTER) // self.CELL_WIDTH)
        self.rows = max(1, self.height() // self.CELL_HEIGHT)
        self.page = first // self.capacity
        self.empty.setGeometry(self.rect())
        for button, x in ((self.previous, 0), (self.next, self.width() - self.GUTTER)):
            button.setGeometry(x, (self.height() - 48) // 2, self.GUTTER, 48)
        if self.capacity != old_capacity or not self.tiles:
            self._render_page()
        else:
            self._position_tiles()

    def _render_page(self) -> None:
        for tile in self.tiles:
            tile.hide()
            tile.deleteLater()
        self.tiles.clear()
        start = self.page * self.capacity
        end = start + self.capacity
        self.empty.setVisible(not self.shortcuts)
        self.previous.setVisible(start > 0)
        self.next.setVisible(end < len(self.shortcuts))
        for shortcut in self.shortcuts[start:end]:
            tile = ShortcutTile(shortcut, self)
            tile.drag_requested.connect(self._drag)
            tile.edit_requested.connect(self.edit_requested)
            tile.delete_requested.connect(self.delete_requested)
            tile.activated.connect(self.activated)
            self.tiles.append(tile)
        self._position_tiles()

    def _position_tiles(self) -> None:
        # Keep a partial page aligned with the same cells as a full page.
        width = self.width() - 2 * self.GUTTER
        for index, tile in enumerate(self.tiles):
            row, column = divmod(index, self.columns)
            x = self.GUTTER + int((column + 0.5) * width / self.columns)
            y = int((row + 0.5) * self.height() / self.rows)
            tile.move(x - tile.width() // 2, y - tile.height() // 2)
            tile.show()

    def _drag(self, tile: ShortcutTile) -> None:
        original_page = self.page
        source = self.page * self.capacity + self.tiles.index(tile)
        # The grid survives page turns, while the original tile may be deleted.
        drag = QDrag(self)
        mime = QMimeData()
        mime.setData("application/x-pc-home-shortcut", b"move")
        drag.setMimeData(mime)
        drag.setPixmap(tile.grab())
        drag.setHotSpot(tile.rect().center())
        self._destination = None
        drag.exec(Qt.DropAction.MoveAction)
        drag.deleteLater()
        self._clear_hover()
        if self._destination is None:
            if self.page != original_page:
                self._change_page(original_page - self.page)
        elif self._destination != source:
            self.reorder_requested.emit(source, self._destination)

    def dragEnterEvent(self, event):
        if event.source() is self:
            event.acceptProposedAction()

    def _slot_at(self, pos) -> int | None:
        width = self.width() - 2 * self.GUTTER
        x = pos.x() - self.GUTTER
        if not (0 <= x < width and 0 <= pos.y() < self.height()):
            return None
        column = x * self.columns // width
        row = pos.y() * self.rows // self.height()
        # Empty cells on the last page append to the folder.
        return min(row * self.columns + column, len(self.tiles) - 1)

    def dragMoveEvent(self, event):
        if event.source() is not self:
            return
        pos = event.position().toPoint()
        slot = self._slot_at(pos)
        if slot is None:
            self._target.hide()
            direction = -1 if pos.x() < self.GUTTER else 1
            if direction != self._direction:
                self._direction = direction
                self._turn.start()
        else:
            self._clear_hover()
            self._target.setGeometry(self.tiles[slot].geometry())
            self._target.show()
            self._target.raise_()
        event.acceptProposedAction()

    def _turn_page(self):
        self._change_page(self._direction)

    def _clear_hover(self):
        self._turn.stop()
        self._direction = 0
        self._target.hide()

    def dragLeaveEvent(self, event):
        self._clear_hover()

    def dropEvent(self, event):
        if event.source() is self:
            slot = self._slot_at(event.position().toPoint())
            if slot is not None:
                self._destination = self.page * self.capacity + slot
                event.acceptProposedAction()
