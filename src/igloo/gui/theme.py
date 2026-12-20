from pathlib import Path

from PyQt6.QtCore import QDir, QEvent, QObject, Qt
from PyQt6.QtGui import QColor, QIcon, QPalette
from PyQt6.QtWidgets import QAbstractButton, QApplication

from igloo.db.entities import ShortcutType

STYLES = Path(__file__).parent / "styles"
PRIMARY_COLOR = "#6096ff"


class _ButtonCursors(QObject):
    def eventFilter(self, widget, event):
        if isinstance(widget, QAbstractButton) and event.type() in (
            QEvent.Type.Polish, QEvent.Type.EnabledChange
        ):
            if widget.isEnabled():
                widget.setCursor(Qt.CursorShape.PointingHandCursor)
            else:
                widget.setCursor(Qt.CursorShape.ArrowCursor)
        return False


def apply_theme(app: QApplication) -> None:
    app.installEventFilter(_ButtonCursors(app))
    app.setStyle("Fusion")
    QDir.setSearchPaths("pchome", [str(STYLES)])
    palette = app.palette()
    role = QPalette.ColorRole
    for key, color in {
        role.Window: "#121417", role.WindowText: "#f1f3f5",
        role.Base: "#191c21", role.Text: "#f1f3f5",
        role.Button: "#22262d", role.ButtonText: "#f1f3f5",
        role.Highlight: PRIMARY_COLOR, role.HighlightedText: "#101826",
        role.Link: "#91b7ff", role.PlaceholderText: "#9ca3af",
    }.items():
        palette.setColor(key, QColor(color))
    app.setPalette(palette)
    app.setStyleSheet((STYLES / "main.qss").read_text(encoding="utf-8"))


def icon(name: str) -> QIcon:
    return QIcon(str(STYLES / f"{name}.svg"))


def default_icon(kind: ShortcutType) -> QIcon:
    return icon(kind.value)
