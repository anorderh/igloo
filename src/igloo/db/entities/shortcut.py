from enum import Enum

from sqlmodel import Field, SQLModel


class ShortcutType(str, Enum):
    SHORTCUT = "shortcut"
    FOLDER = "folder"


class Shortcut(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    label: str
    type: ShortcutType
    cmd: str | None = None
    parent_shortcut_id: int | None = Field(
        default=None, foreign_key="shortcut.id", ondelete="CASCADE", index=True
    )
    order: int
    path: str
    icon_path: str | None = None
