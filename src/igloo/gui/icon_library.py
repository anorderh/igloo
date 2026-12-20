import json
from functools import cache
from pathlib import Path

from PyQt6.QtCore import QByteArray, Qt
from PyQt6.QtGui import QIcon, QIconEngine, QPainter, QPixmap, QPixmapCache
from PyQt6.QtSvg import QSvgRenderer

from igloo.db.entities import ShortcutType
from igloo.gui import theme
from igloo.pathes import ASSETS_DIR

ICONS = Path(__file__).parent / "icons"
PREFIX = "builtin:"


@cache
def catalog() -> dict:
    try:
        return json.loads((ICONS / "catalog.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


class _ThemedIcon(QIconEngine):
    """Resolve the accent when Qt requests a pixmap, including on high-DPI displays."""

    def __init__(self, name: str, svg: bytes):
        super().__init__()
        self.name = name
        self.svg = svg

    def clone(self):
        return _ThemedIcon(self.name, self.svg)

    def pixmap(self, size, mode, state):
        side = min(size.width(), size.height())
        if side <= 0:
            return QPixmap()
        color = theme.PRIMARY_COLOR
        key = f"igloo:{self.name}:{color}:{side}"
        cached = QPixmapCache.find(key)
        if cached is not None:
            return cached

        data = self.svg.replace(b"currentColor", color.encode("ascii"))
        renderer = QSvgRenderer(QByteArray(data))
        if not renderer.isValid():
            return QPixmap()
        image = QPixmap(side, side)
        image.fill(Qt.GlobalColor.transparent)
        with QPainter(image) as painter:
            renderer.render(painter)
        QPixmapCache.insert(key, image)
        return image

    def paint(self, painter, rect, mode, state):
        size = rect.size() * painter.device().devicePixelRatioF()
        image = self.pixmap(size, mode, state)
        painter.drawPixmap(rect, image)


def load_icon(reference: str) -> QIcon:
    if reference.startswith(PREFIX):
        name = reference.removeprefix(PREFIX)
        if name in catalog():
            try:
                svg = (ICONS / f"{name}.svg").read_bytes()
            except OSError:
                return QIcon()
            icon = QIcon(_ThemedIcon(name, svg))
            if not icon.pixmap(32, 32).isNull():
                return icon
    elif reference and Path(reference).name == reference:
        image = QPixmap(str(ASSETS_DIR / reference))
        if not image.isNull():
            return QIcon(image)
    return QIcon()


def resolve_icon(reference: str | None, kind: ShortcutType) -> QIcon:
    icon = load_icon(reference) if reference else QIcon()
    return theme.default_icon(kind) if icon.isNull() else icon
