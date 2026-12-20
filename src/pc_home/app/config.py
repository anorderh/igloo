from dataclasses import dataclass, field
from pathlib import Path
from tempfile import NamedTemporaryFile

import yaml

from pc_home.pathes import CONFIG_PATH


@dataclass
class Config:
    starting_path: str = "/"
    _path: Path = field(default=CONFIG_PATH, repr=False, compare=False)

    @classmethod
    def load(cls, path: Path = CONFIG_PATH) -> "Config":
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("x", encoding="utf-8") as file:
                yaml.safe_dump({"starting_path": cls.starting_path}, file)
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
        return cls(starting_path=starting_path, _path=path)

    def save_starting_path(self, path: str) -> None:
        data = {}
        if self._path.exists():
            data = yaml.safe_load(self._path.read_text(encoding="utf-8"))
            if data is None:
                data = {}
            if not isinstance(data, dict):
                raise ValueError(f"Expected a YAML mapping in {self._path}")
        data["starting_path"] = path
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=self._path.parent, delete=False) as file:
            temp = Path(file.name)
        try:
            temp.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
            temp.replace(self._path)
        finally:
            temp.unlink(missing_ok=True)
        self.starting_path = path
