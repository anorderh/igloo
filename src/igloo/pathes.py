import os
from pathlib import Path

IGLOO_PRODUCTION = os.getenv("IGLOO_PRODUCTION", "").lower() in ("1", "true", "yes")
IGLOO_APP_DIR = (
    # Dev installation path.
    Path(__file__).resolve().parents[2] / "dev"
    if not IGLOO_PRODUCTION
    # Normal installation path.
    else Path("/opt/igloo")
)

DB_PATH = IGLOO_APP_DIR / "igloo.db"
CONFIG_PATH = IGLOO_APP_DIR / "config.yaml"
ASSETS_DIR = IGLOO_APP_DIR / "assets"
DESKTOP_PATH = Path("/usr/share/applications/igloo.desktop")
AUTOSTART_PATH = Path.home() / ".config/autostart/igloo.desktop"
