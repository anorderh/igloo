from collections.abc import Sequence

from PyQt6.QtCore import QMimeData, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QDrag, QResizeEvent
from PyQt6.QtWidgets import QLabel, QToolButton, QWidget

from igloo.db.entities import Shortcut, ShortcutType
from igloo.gui.theme import icon
from .shortcut_tile import ShortcutTile


class ShortcutGrid(QWidget):
    activated = pyqtSignal(object)
    move_into_folder_requested = pyqtSignal(object, object)
    reorder_requested = pyqtSignal(int, int)
    edit_requested = pyqtSignal(object)
    delete_requested = pyqtSignal(object)
    GUTTER = 36
    SPACING = 8

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.shortcuts: list[Shortcut] = []
        self.tiles: list[ShortcutTile] = []
        self.page = 0
        self.columns = self.rows = 1
        self.empty = QLabel("No shortcuts", self)
        self.empty.setObjectName("empty")
        self.empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.previous = self._caret(Qt.ArrowType.LeftArrow, "Previous page", -1)
        self.next = self._caret(Qt.ArrowType.RightArrow, "Next page", 1)
        self.setAcceptDrops(True)
        self._target = QWidget(self)
        self._target.setObjectName("dropTarget")
        self._target.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._target.hide()
        self._line = QWidget(self)
        self._line.setObjectName("insertionLine")
        self._line.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._line.hide()
        self._turn = QTimer(self, singleShot=True, interval=600)
        self._turn.timeout.connect(self._turn_page)
        self._direction = 0
        # Match the tile stylesheet when measuring labels on other pages.
        self._measure_button = QToolButton(self)
        self._measure_button.setObjectName("shortcutTile")
        self._measure_button.hide()
        self.tile_size = ""
        self.set_tile_options("medium", "ellipsis")

    def set_tile_options(self, size: str, label_overflow: str) -> None:
        if size == self.tile_size and label_overflow == self.label_overflow:
            return
        self.label_overflow = label_overflow
        self.tile_size = size
        self._update_cell_size()
        self._layout_tiles(rebuild=True)

    def _update_cell_size(self) -> None:
        width, height, _ = ShortcutTile.SIZES[self.tile_size]
        if self.label_overflow == "wrap":
            self._measure_button.ensurePolished()
            font = self._measure_button.font()
            for shortcut in self.shortcuts:
                layout = ShortcutTile.layout_label(shortcut.label, self.tile_size, font)
                height = max(height, ShortcutTile.wrapped_height(self.tile_size, layout))
        self.cell_width = width + self.SPACING
        self.cell_height = height + self.SPACING
        self.setMinimumSize(2 * self.GUTTER + self.cell_width, self.cell_height)

    def _caret(self, arrow: Qt.ArrowType, label: str, step: int) -> QToolButton:
        button = QToolButton(self)
        button.setArrowType(arrow)
        button.setAccessibleName(label)
        button.setToolTip(label)
        button.setObjectName("caret")
        button.clicked.connect(lambda: self._change_page(step))
        return button

    @property
    def capacity(self) -> int:
        return self.columns * self.rows

    def set_shortcuts(self, shortcuts: Sequence[Shortcut], page: int = 0) -> None:
        self.shortcuts = list(shortcuts)
        self._update_cell_size()
        self._layout_tiles(rebuild=True, page=page)

    def _change_page(self, step: int) -> None:
        target = self.page + step
        if 0 <= target * self.capacity < len(self.shortcuts):
            self.page = target
            self._render_page()

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self._layout_tiles()

    def _layout_tiles(self, rebuild: bool = False, page: int | None = None) -> None:
        first = self.page * self.capacity
        old_capacity = self.capacity
        self.columns = max(1, (self.width() - 2 * self.GUTTER) // self.cell_width)
        self.rows = max(1, self.height() // self.cell_height)
        last_page = max(0, (len(self.shortcuts) - 1) // self.capacity)
        target = first // self.capacity if page is None else page
        self.page = max(0, min(target, last_page))
        self.empty.setGeometry(self.rect())
        for button, x in ((self.previous, 0), (self.next, self.width() - self.GUTTER)):
            button.setGeometry(x, (self.height() - 48) // 2, self.GUTTER, 48)
        if rebuild or self.capacity != old_capacity or not self.tiles:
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
            tile = ShortcutTile(shortcut, self, self.tile_size, self.label_overflow)
            tile.setFixedHeight(self.cell_height - self.SPACING)
            tile.drag_requested.connect(self._drag)
            tile.edit_requested.connect(self.edit_requested)
            tile.delete_requested.connect(self.delete_requested)
            tile.activated.connect(self.activated)
            self.tiles.append(tile)
        self._position_tiles()

    def _position_tiles(self) -> None:
        rows = (len(self.tiles) + self.columns - 1) // self.columns
        top = (self.height() - rows * self.cell_height) // 2
        for index, tile in enumerate(self.tiles):
            row, column = divmod(index, self.columns)
            count = min(self.columns, len(self.tiles) - row * self.columns)
            left = (self.width() - count * self.cell_width) // 2
            x = left + column * self.cell_width + (self.cell_width - tile.width()) // 2
            y = top + row * self.cell_height + (self.cell_height - tile.height()) // 2
            tile.move(x, y)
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
        drag.setDragCursor(icon("closed-hand").pixmap(24, 24), Qt.DropAction.MoveAction)
        self._source = source
        self._destination = None
        drag.exec(Qt.DropAction.MoveAction)
        drag.deleteLater()
        self._clear_hover()
        if self._destination is None:
            if self.page != original_page:
                self._change_page(original_page - self.page)
            return

        slot, zone = self._destination
        index = self.page * self.capacity + slot
        if zone == "inside":
            self.move_into_folder_requested.emit(self.shortcuts[source], self.shortcuts[index])
        else:
            destination = index + (zone == "after")
            if source < destination:
                destination -= 1
            if destination != source:
                self.reorder_requested.emit(source, destination)

    def dragEnterEvent(self, event):
        if event.source() is self:
            event.acceptProposedAction()

    def _drop_at(self, pos) -> tuple[int, str] | None:
        if not self.tiles or not self.rect().contains(pos):
            return None
        if not self.GUTTER <= pos.x() < self.width() - self.GUTTER:
            return None

        # Use actual tile centers so short rows and partial pages match the preview.
        def distance(index):
            delta = self.tiles[index].geometry().center() - pos
            return delta.x() ** 2 + delta.y() ** 2

        slot = min(range(len(self.tiles)), key=distance)
        index = self.page * self.capacity + slot
        if index == self._source:
            return None
        rect = self.tiles[slot].geometry()
        x = pos.x() - rect.left()
        if (self.shortcuts[index].type == ShortcutType.FOLDER and rect.contains(pos)
                and rect.width() <= 4 * x < 3 * rect.width()):
            return slot, "inside"
        return slot, "before" if 2 * x < rect.width() else "after"

    def dragMoveEvent(self, event):
        if event.source() is not self:
            return
        pos = event.position().toPoint()
        if not self.GUTTER <= pos.x() < self.width() - self.GUTTER:
            self._target.hide()
            self._line.hide()
            direction = -1 if pos.x() < self.GUTTER else 1
            if direction != self._direction:
                self._direction = direction
                self._turn.start()
        else:
            self._clear_hover()
            drop = self._drop_at(pos)
            if drop is None:
                event.ignore()
                return
            slot, zone = drop
            rect = self.tiles[slot].geometry()
            if zone == "inside":
                marker = self._target
                marker.setGeometry(rect)
            else:
                marker = self._line
                x = (rect.left() - self.SPACING // 2 if zone == "before"
                     else rect.right() + 1 + self.SPACING // 2)
                marker.setGeometry(x - 2, rect.top(), 4, rect.height())
            marker.show()
            marker.raise_()
        event.acceptProposedAction()

    def _turn_page(self):
        self._change_page(self._direction)

    def _clear_hover(self):
        self._turn.stop()
        self._direction = 0
        self._target.hide()
        self._line.hide()

    def dragLeaveEvent(self, event):
        self._clear_hover()

    def dropEvent(self, event):
        if event.source() is self:
            self._destination = self._drop_at(event.position().toPoint())
            if self._destination is not None:
                event.acceptProposedAction()
