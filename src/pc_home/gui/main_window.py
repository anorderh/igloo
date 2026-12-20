from PyQt6.QtWidgets import QMainWindow

from pc_home.app.config import Config
from pc_home.db import Database


class MainWindow(QMainWindow):
    def __init__(self, db: Database, config: Config):
        super().__init__()
        self.db = db
        self.config = config
        self.setWindowTitle("PC Home")
        self.resize(900, 700)
