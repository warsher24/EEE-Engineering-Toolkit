"""Local JSON-backed calculation history."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class HistoryEntry:
    name: str
    formula: str
    result: str
    steps: tuple[str, ...]
    created_at: str

    @classmethod
    def create(
        cls, name: str, formula: str, result: str, steps: tuple[str, ...]
    ) -> "HistoryEntry":
        return cls(
            name=name,
            formula=formula,
            result=result,
            steps=steps,
            created_at=datetime.now().astimezone().isoformat(timespec="seconds"),
        )


def default_history_path() -> Path:
    data_directory = os.environ.get("LOCALAPPDATA")
    if data_directory:
        return Path(data_directory) / "EEE Engineering Toolkit" / "history.json"
    return Path.home() / ".eee_engineering_toolkit" / "history.json"


class HistoryStore:
    """Keep the most recent calculations in a small local JSON file."""

    def __init__(self, path: Path | str | None = None, limit: int = 100) -> None:
        if limit < 1:
            raise ValueError("History limit must be at least one.")
        self.path = Path(path) if path is not None else default_history_path()
        self.limit = limit
        self.entries = self._read()

    def _read(self) -> list[HistoryEntry]:
        if not self.path.exists():
            return []
        try:
            raw: Any = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            raise ValueError(f"Could not read calculation history: {error}") from error
        if not isinstance(raw, list):
            raise ValueError("Calculation history must contain a JSON list.")

        entries: list[HistoryEntry] = []
        for item in raw:
            if not isinstance(item, dict):
                raise ValueError("Calculation history contains an invalid entry.")
            try:
                entries.append(
                    HistoryEntry(
                        name=str(item["name"]),
                        formula=str(item["formula"]),
                        result=str(item["result"]),
                        steps=tuple(str(step) for step in item["steps"]),
                        created_at=str(item["created_at"]),
                    )
                )
            except (KeyError, TypeError) as error:
                raise ValueError(
                    "Calculation history contains an incomplete entry."
                ) from error
        return entries[-self.limit :]

    def _write(self, entries: list[HistoryEntry]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = self.path.with_suffix(self.path.suffix + ".tmp")
        try:
            temporary_path.write_text(
                json.dumps([asdict(entry) for entry in entries], indent=2),
                encoding="utf-8",
            )
            temporary_path.replace(self.path)
        except OSError as error:
            raise OSError(f"Could not save calculation history: {error}") from error

    def add(self, entry: HistoryEntry) -> None:
        updated = (self.entries + [entry])[-self.limit :]
        self._write(updated)
        self.entries = updated

    def clear(self) -> None:
        self._write([])
        self.entries = []

    def recent(self, count: int | None = None) -> list[HistoryEntry]:
        entries = list(reversed(self.entries))
        return entries if count is None else entries[:count]
