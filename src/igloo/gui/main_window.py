import subprocess
from threading import Thread

from PyQt6.QtWidgets import QMainWindow, QMessageBox, QVBoxLayout, QWidget
from sqlmodel import select
from sqlalchemy.exc import SQLAlchemyError
from yaml import YAMLError

from igloo.app.config import Config
from igloo.app.shortcuts import ShortcutManager
from igloo.db import Database
from igloo.db.entities import Shortcut, ShortcutType
from igloo.gui.components.app_bar import AppBar
from igloo.gui.components.app_container import AppContainer
from igloo.gui.modals.settings_modal import SettingsModal
from igloo.gui.modals.shortcut_modal import ShortcutModal


class MainWindow(QMainWindow):
    def __init__(self, db: Database, config: Config):
        super().__init__()
        self.db = db
        self.config = config
        self.manager = ShortcutManager(db, config)
        self.setWindowTitle("Igloo")
        self.resize(900, 760)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.app_bar = AppBar()
        self.container = AppContainer()
        self.grid = self.container.grid
        self.grid.set_tile_options(config.tile_size, config.label_overflow)
        layout.addWidget(self.app_bar)
        layout.addWidget(self.container, 1)
        self.setCentralWidget(content)

        self.container.breadcrumb.navigate_requested.connect(self.load_folder)
        self.app_bar.create_requested.connect(self._edit)
        self.app_bar.settings_requested.connect(self._settings)
        self.grid.edit_requested.connect(self._edit)
        self.grid.delete_requested.connect(self._delete)
        self.grid.activated.connect(self._activate)
        self.grid.move_into_folder_requested.connect(self._move_into_folder)
        self.grid.reorder_requested.connect(self._reorder)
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

    def load_folder(self, folder_id: int | None, *, page: int = 0) -> None:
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
        self.container.breadcrumb.set_path(self.folders)
        self.grid.set_shortcuts(children, page)

    def _edit(self, item: Shortcut | None = None) -> None:
        dialog = ShortcutModal(self, self.manager, self.current_folder_id, item)
        if dialog.exec():
            self.load_folder(self.current_folder_id, page=self.grid.page)
        dialog.deleteLater()

    def _settings(self) -> None:
        dialog = SettingsModal(self, self.manager)
        if dialog.exec():
            self.grid.set_tile_options(self.config.tile_size, self.config.label_overflow)
        dialog.deleteLater()

    def _delete(self, item: Shortcut) -> None:
        message = f'Delete “{item.label}”?'
        if item.type == ShortcutType.FOLDER:
            message += "\nAll nested shortcuts and folders will also be deleted."
        buttons = QMessageBox.StandardButton
        dialog = QMessageBox(QMessageBox.Icon.Warning, "Confirm deletion", message,
                             buttons.Yes | buttons.Cancel, self)
        dialog.setDefaultButton(buttons.Cancel)
        delete = dialog.button(buttons.Yes)
        delete.setText("Delete")
        delete.setObjectName("delete")
        delete.style().unpolish(delete)
        delete.style().polish(delete)
        result = dialog.exec()
        dialog.deleteLater()
        if result != buttons.Yes:
            return
        try:
            self.manager.delete(item)
        except (OSError, ValueError, SQLAlchemyError, YAMLError) as error:
            QMessageBox.warning(self, "Could not delete", str(error))
        self.load_folder(self.current_folder_id, page=self.grid.page)

    def _move_into_folder(self, item: Shortcut, folder: Shortcut) -> None:
        try:
            self.manager.save(item.id, folder.id, item.label, item.type,
                              item.cmd or "", item.icon_path)
        except (OSError, ValueError, SQLAlchemyError, YAMLError) as error:
            QMessageBox.warning(self, "Could not move item", str(error))
        self.load_folder(self.current_folder_id, page=self.grid.page)

    def _reorder(self, source: int, destination: int) -> None:
        ids = [item.id for item in self.grid.shortcuts]
        ids.insert(destination, ids.pop(source))
        try:
            self.manager.reorder(self.current_folder_id, ids)
        except (SQLAlchemyError, ValueError) as error:
            QMessageBox.warning(self, "Could not reorder shortcuts", str(error))
        self.load_folder(self.current_folder_id, page=self.grid.page)
