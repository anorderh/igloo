import os
from pathlib import Path

IGLOO_PRODUCTION = os.getenv("IGLOO_PRODUCTION", "").lower() in ("1", "true", "yes")
if IGLOO_PRODUCTION:
    IGLOO_APP_DIR = Path.home() / ".local/share/igloo"
    CONFIG_PATH = Path.home() / ".config/igloo/config.yaml"
else:
    IGLOO_APP_DIR = Path(__file__).resolve().parents[2] / "dev"
    CONFIG_PATH = IGLOO_APP_DIR / "config.yaml"

DB_PATH = IGLOO_APP_DIR / "igloo.db"
ASSETS_DIR = IGLOO_APP_DIR / "assets"
DESKTOP_PATH = Path("/usr/share/applications/igloo.desktop")
AUTOSTART_PATH = Path.home() / ".config/autostart/igloo.desktop"
