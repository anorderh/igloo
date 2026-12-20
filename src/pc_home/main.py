import sys

from PyQt6.QtWidgets import QApplication

from pc_home.app.config import Config
from pc_home.db import Database
from pc_home.gui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    db = Database()
    config = Config.load()
    window = MainWindow(db, config)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
