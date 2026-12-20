from pathlib import Path

from sqlalchemy import event
from sqlmodel import Session, SQLModel, create_engine

from pc_home.pathes import DB_PATH

from .entities import Shortcut  # Register the table with SQLModel.metadata.


class Database:
    def __init__(self, path: Path = DB_PATH):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.engine = create_engine(f"sqlite:///{path}")

        @event.listens_for(self.engine, "connect")
        def enable_foreign_keys(connection, _record):
            connection.execute("PRAGMA foreign_keys=ON")

        SQLModel.metadata.create_all(self.engine)

    def session(self) -> Session:
        return Session(self.engine)
