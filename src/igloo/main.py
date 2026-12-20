import os
import sys

from PyQt6.QtWidgets import QApplication


def production() -> int:
    os.environ["IGLOO_PRODUCTION"] = "1"
    return main()


def main() -> int:
    from igloo.app.config import Config
    from igloo.db import Database
    from igloo.gui.main_window import MainWindow
    from igloo.gui.theme import apply_theme

    app = QApplication(sys.argv)
    apply_theme(app)
    db = Database()
    config = Config.load()
    window = MainWindow(db, config)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
