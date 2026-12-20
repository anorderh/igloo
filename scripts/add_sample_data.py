"""Add a browser shortcut to the existing development database."""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "dev" / "pc_home.db"


def main() -> None:
    if not DB_PATH.is_file():
        print(f"No database at {DB_PATH}. Skipping.")
        return

    with sqlite3.connect(f"{DB_PATH.as_uri()}?mode=rw", uri=True) as db:
        result = db.execute("""
            INSERT INTO shortcut (label, type, cmd, "order", path)
            SELECT 'Web Browser', 'SHORTCUT', 'xdg-open https://google.com',
                   (SELECT COALESCE(MAX("order"), -1) + 1 FROM shortcut
                    WHERE parent_shortcut_id IS NULL), '/Web Browser'
            WHERE NOT EXISTS (SELECT 1 FROM shortcut WHERE path = '/Web Browser')
        """)
        print("Added Web Browser." if result.rowcount else "Web Browser already exists.")


if __name__ == "__main__":
    main()
