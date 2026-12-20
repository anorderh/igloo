import subprocess
from sqlmodel import Session, select
from pc_home.app.config import Config
from pc_home.db import Database
from pc_home.db.entities import Shortcut, ShortcutType


def validate_command(command: str) -> None:
    if not command.strip():
        raise ValueError("Enter a Bash command.")
    result = subprocess.run(
        ["/bin/bash", "--noprofile", "--norc", "-n", "-c", command],
        capture_output=True, text=True, env={},
    )
    if result.returncode:
        raise ValueError(result.stderr.strip() or "Invalid Bash syntax.")


def within(path: str, folder: str) -> bool:
    return path == folder or path.startswith(folder + "/")


class ShortcutManager:
    def __init__(self, db: Database, config: Config):
        self.db = db
        self.config = config

    def folders(self) -> list[Shortcut]:
        with self.db.session() as session:
            return list(session.exec(
                select(Shortcut).where(Shortcut.type == ShortcutType.FOLDER)
                .order_by(Shortcut.path)
            ))

    def _commit(self, session: Session, old: str | None, new: str | None) -> None:
        # Flush SQL first so a failed settings write can still roll back the edit.
        session.flush()
        previous = self.config.starting_path
        path = previous.rstrip("/")
        if old and within(path, old):
            target = new + path[len(old):] if new else "/"
            if target != previous:
                self.config.save_starting_path(target)
        try:
            session.commit()
        except Exception:
            if self.config.starting_path != previous:
                self.config.save_starting_path(previous)
            raise

    def save(self, item_id: int | None, parent_id: int | None, label: str,
             kind: ShortcutType, command: str, icon: str | None) -> None:
        label = label.strip()
        if not label or "/" in label or label in (".", ".."):
            raise ValueError("Enter a name without slashes or relative path components.")
        if kind == ShortcutType.SHORTCUT:
            validate_command(command)

        with self.db.session() as session:
            items = {item.id: item for item in session.exec(select(Shortcut))}
            item = items.get(item_id)
            if item_id is not None and item is None:
                raise ValueError("This item no longer exists.")
            parent = items.get(parent_id)
            if parent_id is not None and (not parent or parent.type != ShortcutType.FOLDER):
                raise ValueError("Select an existing parent folder.")
            old = item.path if item and item.type == ShortcutType.FOLDER else None
            if old and parent and within(parent.path, old):
                raise ValueError("A folder cannot be moved inside itself.")
            path = f"{parent.path if parent else ''}/{label}"
            siblings = [s for s in items.values() if s.parent_shortcut_id == parent_id]
            if any(s.id != item_id and s.label == label for s in siblings):
                raise ValueError("That name is already used in this folder.")

            if old:
                for child in items.values():
                    if child.path.startswith(old + "/"):
                        if kind != ShortcutType.FOLDER:
                            raise ValueError("Move the contents out of this folder first.")
                        child.path = path + child.path[len(old):]

            order = (item.order if item and item.parent_shortcut_id == parent_id
                     else max((s.order for s in siblings), default=-1) + 1)
            if item is None:
                item = Shortcut(label=label, type=kind, path=path, order=order)
                session.add(item)
            item.label = label
            item.path = path
            item.parent_shortcut_id = parent_id
            item.type = kind
            item.order = order
            item.icon_path = icon
            item.cmd = command if kind == ShortcutType.SHORTCUT else None
            self._commit(session, old, path if kind == ShortcutType.FOLDER else None)

    def delete(self, shortcut: Shortcut) -> None:
        with self.db.session() as session:
            item = session.get(Shortcut, shortcut.id)
            if not item or item.path != shortcut.path or item.type != shortcut.type:
                raise ValueError("The item has changed. Please try again.")
            old = item.path if item.type == ShortcutType.FOLDER else None
            session.delete(item)  # SQLite cascades to descendants.
            self._commit(session, old, None)

    def reorder(self, parent_id: int | None, ordered_ids: list[int]) -> None:
        with self.db.session() as session:
            siblings = session.exec(
                select(Shortcut).where(Shortcut.parent_shortcut_id == parent_id)
            )
            items = {item.id: item for item in siblings}
            if len(ordered_ids) != len(items) or set(ordered_ids) != items.keys():
                raise ValueError("The folder contents changed. Please try again.")
            for order, item_id in enumerate(ordered_ids):
                items[item_id].order = order
            session.commit()
