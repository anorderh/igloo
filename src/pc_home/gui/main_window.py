import subprocess
from threading import Thread

from PyQt6.QtWidgets import QMainWindow, QMessageBox, QVBoxLayout, QWidget
from sqlmodel import select

from pc_home.app.config import Config
from pc_home.db import Database
from pc_home.db.entities import Shortcut, ShortcutType
from pc_home.gui.components.app_bar import AppBar
from pc_home.gui.components.shortcut_grid import ShortcutGrid


class MainWindow(QMainWindow):
    def __init__(self, db: Database, config: Config):
        super().__init__()
        self.db = db
        self.config = config
        self.setWindowTitle("PC Home")
        self.resize(900, 700)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.app_bar = AppBar()
        self.grid = ShortcutGrid()
        layout.addWidget(self.app_bar)
        layout.addWidget(self.grid, 1)
        self.setCentralWidget(content)

        self.app_bar.navigate_requested.connect(self.load_folder)
        self.grid.activated.connect(self._activate)
        self.load_folder(self._starting_folder_id())

    def _starting_folder_id(self) -> int | None:
        path = self.config.starting_path.rstrip("/")
        if not path:
            return None
        with self.db.session() as session:
            return session.exec(
                select(Shortcut.id).where(
                    Shortcut.type == ShortcutType.FOLDER, Shortcut.path == path
                )
            ).first()

    def _activate(self, shortcut: Shortcut) -> None:
        if shortcut.type == ShortcutType.FOLDER:
            self.load_folder(shortcut.id)
            return

        if not shortcut.cmd or not shortcut.cmd.strip():
            QMessageBox.warning(self, "Cannot launch shortcut", "No command is configured.")
            return

        try:
            process = subprocess.Popen(
                ["/bin/bash", "-c", shortcut.cmd],
                stdin=subprocess.DEVNULL,
                start_new_session=True,
            )
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Cannot launch shortcut", str(error))
            return

        # Reap the child without blocking Qt or delaying application shutdown.
        Thread(target=process.wait, daemon=True).start()

    def load_folder(self, folder_id: int | None) -> None:
        with self.db.session() as session:
            # Follow parent IDs so breadcrumbs also work on a nested startup path.
            folders = []
            seen = set()
            current = folder_id
            while current is not None:
                folder = session.get(Shortcut, current)
                if not folder or folder.type != ShortcutType.FOLDER or current in seen:
                    # A missing ancestor or cycle makes the path unusable.
                    folders.clear()
                    folder_id = None
                    break
                folders.append(folder)
                seen.add(current)
                current = folder.parent_shortcut_id

            children = session.exec(
                select(Shortcut)
                .where(Shortcut.parent_shortcut_id == folder_id)
                .order_by(Shortcut.order, Shortcut.id)
            ).all()

        self.current_folder_id = folder_id
        self.folders = folders[::-1]
        self.app_bar.set_path(self.folders)
        self.grid.set_shortcuts(children)
