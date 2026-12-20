from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QDialog, QDialogButtonBox, QHBoxLayout, QLabel, QLineEdit, QListView,
    QListWidget, QListWidgetItem, QVBoxLayout,
)

from igloo.gui.icon_library import PREFIX, catalog, load_icon
from igloo.pathes import ASSETS_DIR


class IconPickerDialog(QDialog):
    def __init__(self, parent, current: str | None):
        super().__init__(parent)
        self.setWindowTitle("Choose icon")
        self.resize(720, 500)
        layout = QVBoxLayout(self)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search icons…")
        self.search.setClearButtonEnabled(True)
        layout.addWidget(self.search)
        body = QHBoxLayout()
        layout.addLayout(body, 1)
        self.groups = QListWidget()
        self.groups.setFixedWidth(155)
        self.groups.addItem("All icons")
        self.groups.addItems(list(dict.fromkeys(group for group, _ in catalog().values())))
        self.groups.addItem("My images")
        self.groups.setCurrentRow(0)
        body.addWidget(self.groups)
        self.grid = QListWidget()
        self.grid.setObjectName("iconGrid")
        self.grid.setViewMode(QListView.ViewMode.IconMode)
        self.grid.setResizeMode(QListView.ResizeMode.Adjust)
        self.grid.setMovement(QListView.Movement.Static)
        self.grid.setIconSize(QSize(36, 36))
        self.grid.setGridSize(QSize(100, 72))
        self.grid.setUniformItemSizes(True)
        body.addWidget(self.grid, 1)
        self.status = QLabel()
        layout.addWidget(self.status)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                                   QDialogButtonBox.StandardButton.Cancel)
        self.select = buttons.button(QDialogButtonBox.StandardButton.Ok)
        self.select.setText("Select")
        self.select.setDefault(True)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        for name, (group, tags) in catalog().items():
            self._add(PREFIX + name, name.replace("-", " ").title(), group, tags)
        for path in sorted(ASSETS_DIR.glob("*.png")):
            self._add(path.name, f"Image {path.stem[:6]}", "My images", [path.name])

        self.grid.currentItemChanged.connect(self._selection_changed)
        self.grid.itemDoubleClicked.connect(self.accept)
        self.groups.currentRowChanged.connect(self._filter)
        self.search.textChanged.connect(self._filter)
        for row in range(self.grid.count()):
            item = self.grid.item(row)
            if item.data(Qt.ItemDataRole.UserRole) == current:
                self.grid.setCurrentItem(item)
                self.grid.scrollToItem(item)
                break
        self._selection_changed()
        self.search.setFocus()

    def _add(self, reference, label, group, tags):
        icon = load_icon(reference)
        if icon.isNull():
            return
        if group == "My images":
            icon = QIcon(icon.pixmap(72, 72))
        item = QListWidgetItem(icon, label)
        item.setToolTip(label)
        item.setData(Qt.ItemDataRole.UserRole, reference)
        item.setData(Qt.ItemDataRole.UserRole + 1, group)
        item.setData(Qt.ItemDataRole.UserRole + 2, " ".join([label, *tags]).casefold())
        self.grid.addItem(item)

    @property
    def reference(self) -> str | None:
        item = self.grid.currentItem()
        if item and not item.isHidden():
            return item.data(Qt.ItemDataRole.UserRole)
        return None

    def _filter(self):
        group = self.groups.currentItem().text()
        words = self.search.text().casefold().split()
        first = None
        for row in range(self.grid.count()):
            item = self.grid.item(row)
            category = item.data(Qt.ItemDataRole.UserRole + 1)
            keywords = item.data(Qt.ItemDataRole.UserRole + 2)
            matches = (group == "All icons" or group == category) and all(
                word in keywords for word in words)
            item.setHidden(not matches)
            if matches and first is None:
                first = item
        if not self.reference:
            self.grid.setCurrentItem(first)
        self._selection_changed()
        if first is None:
            self.status.setText("No matching icons.")

    def _selection_changed(self):
        self.select.setEnabled(bool(self.reference))
        self.status.setText(self.grid.currentItem().text() if self.reference else "Choose an icon.")
