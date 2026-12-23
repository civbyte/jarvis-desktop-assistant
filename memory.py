"""Local, single-user storage for the Jarvis desktop assistant."""
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


class Store:
    def __init__(self, directory: Path):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.path = self.directory / "memory.json"

    def load(self) -> dict:
        if not self.path.exists():
            return {}
        data = json.loads(self.path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("Memory file must contain a JSON object.")
        return data

    def remember(self, key: str, value: str) -> None:
        data = self.load()
        data[key] = value
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=self.directory, delete=False
        ) as handle:
            temporary = Path(handle.name)
            json.dump(data, handle, ensure_ascii=False, indent=2)
        try:
            os.replace(temporary, self.path)
        finally:
            temporary.unlink(missing_ok=True)

    def append(self, kind: str, value: str) -> None:
        if kind not in {"notes", "reminders"}:
            raise ValueError("Unknown list type.")
        with (self.directory / f"{kind}.txt").open("a", encoding="utf-8") as handle:
            handle.write(value + "\n")

    def entries(self, kind: str) -> str:
        if kind not in {"notes", "reminders"}:
            raise ValueError("Unknown list type.")
        path = self.directory / f"{kind}.txt"
        return path.read_text(encoding="utf-8").strip() if path.exists() else ""
