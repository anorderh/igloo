from dataclasses import dataclass
from pathlib import Path

import yaml

from pc_home.pathes import CONFIG_PATH


@dataclass
class Config:
    starting_path: str = "/"

    @classmethod
    def load(cls, path: Path = CONFIG_PATH) -> "Config":
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("x", encoding="utf-8") as file:
                yaml.safe_dump({"starting_path": cls.starting_path}, file)
            return cls()

        with path.open(encoding="utf-8") as file:
            data = yaml.safe_load(file)
        if data is None:
            return cls()
        if not isinstance(data, dict):
            raise ValueError(f"Expected a YAML mapping in {path}")

        starting_path = data.get("starting_path", cls.starting_path)
        if not isinstance(starting_path, str) or not starting_path.startswith("/"):
            raise ValueError(f"starting_path in {path} must start with '/'")
        return cls(starting_path=starting_path)
