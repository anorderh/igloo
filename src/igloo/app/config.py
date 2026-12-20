import shutil
from dataclasses import dataclass, field
from pathlib import Path
from tempfile import NamedTemporaryFile

import yaml

from igloo.pathes import AUTOSTART_PATH, CONFIG_PATH, DESKTOP_PATH


TILE_SIZES = ("small", "medium", "large")


@dataclass
class Config:
    starting_path: str = "/"
    tile_size: str = "medium"
    _path: Path = field(default=CONFIG_PATH, repr=False, compare=False)

    @classmethod
    def load(cls, path: Path = CONFIG_PATH) -> "Config":
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("x", encoding="utf-8") as file:
                yaml.safe_dump({"starting_path": cls.starting_path, "tile_size": cls.tile_size}, file)
            return cls(_path=path)

        with path.open(encoding="utf-8") as file:
            data = yaml.safe_load(file)
        if data is None:
            return cls(_path=path)
        if not isinstance(data, dict):
            raise ValueError(f"Expected a YAML mapping in {path}")

        starting_path = data.get("starting_path", cls.starting_path)
        if not isinstance(starting_path, str) or not starting_path.startswith("/"):
            raise ValueError(f"starting_path in {path} must start with '/'")
        tile_size = data.get("tile_size")
        if tile_size not in TILE_SIZES:
            tile_size = cls.tile_size
        return cls(starting_path=starting_path, tile_size=tile_size, _path=path)

    @staticmethod
    def is_autostart_enabled() -> bool:
        return AUTOSTART_PATH.is_file()

    @staticmethod
    def set_autostart(enabled: bool) -> None:
        if enabled:
            AUTOSTART_PATH.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(DESKTOP_PATH, AUTOSTART_PATH)
        else:
            AUTOSTART_PATH.unlink(missing_ok=True)

    def save_starting_path(self, path: str) -> None:
        self.save_settings(path, self.tile_size)

    def save_settings(self, path: str, tile_size: str) -> None:
        data = {}
        if self._path.exists():
            data = yaml.safe_load(self._path.read_text(encoding="utf-8"))
            if data is None:
                data = {}
            if not isinstance(data, dict):
                raise ValueError(f"Expected a YAML mapping in {self._path}")
        data["starting_path"] = path
        data["tile_size"] = tile_size
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=self._path.parent, delete=False) as file:
            temp = Path(file.name)
        try:
            temp.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
            temp.replace(self._path)
        finally:
            temp.unlink(missing_ok=True)
        self.starting_path = path
        self.tile_size = tile_size
