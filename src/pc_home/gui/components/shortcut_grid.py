from collections.abc import Sequence

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QResizeEvent
from PyQt6.QtWidgets import QLabel, QToolButton, QWidget

from pc_home.db.entities import Shortcut
from .shortcut_tile import ShortcutTile


class ShortcutGrid(QWidget):
    activated = pyqtSignal(object)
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
            tile.edit_requested.connect(self.edit_requested)
            tile.delete_requested.connect(self.delete_requested)
            tile.clicked.connect(lambda checked, item=shortcut: self.activated.emit(item))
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
