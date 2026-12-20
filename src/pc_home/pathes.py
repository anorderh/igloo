import os
from pathlib import Path

DEV_MODE = os.getenv("PC_HOME_DEV_MODE", "").lower() in ("1", "true", "yes")

PC_HOME_APP_DIR = (
    # Dev installation path.
    Path(__file__).resolve().parents[2] / "dev"
    if DEV_MODE
    # Normal installation path.
    else Path("/opt/pc_home")
)

DB_PATH = PC_HOME_APP_DIR / "pc_home.db"
CONFIG_PATH = PC_HOME_APP_DIR / "config.yaml"
ASSETS_DIR = PC_HOME_APP_DIR / "assets"