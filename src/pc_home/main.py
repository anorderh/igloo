import os
import sys

from PyQt6.QtWidgets import QApplication


def production() -> int:
    os.environ["PC_HOME_PRODUCTION"] = "1"
    return main()


def main() -> int:
    from pc_home.app.config import Config
    from pc_home.db import Database
    from pc_home.gui.main_window import MainWindow
    from pc_home.gui.theme import apply_theme

    app = QApplication(sys.argv)
    apply_theme(app)
    db = Database()
    config = Config.load()
    window = MainWindow(db, config)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
