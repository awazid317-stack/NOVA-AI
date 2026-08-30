"""Small, local, persistent memory store for NOVA AI.

Only explicit ``remember ...`` requests are saved.  This keeps the feature
predictable and prevents accidentally retaining sensitive details mentioned in
ordinary conversation.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any


class MemoryStore:
    """Persist user-approved notes in a JSON file, grouped by user id."""

    def __init__(self, path: str | Path = ".nova_memory.json") -> None:
        self.path = Path(path)

    def _load(self) -> dict[str, list[str]]:
        if not self.path.exists():
            return {}
        try:
            data: Any = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}
        if not isinstance(data, dict):
            return {}
        return {
            str(user_id): [str(note) for note in notes if isinstance(note, str)]
            for user_id, notes in data.items()
            if isinstance(notes, list)
        }

    def _save(self, data: dict[str, list[str]]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(
            "w", encoding="utf-8", dir=self.path.parent, delete=False
        ) as temporary:
            json.dump(data, temporary, indent=2, ensure_ascii=False)
            temporary.write("\n")
            temp_path = Path(temporary.name)
        os.replace(temp_path, self.path)

    def notes(self, user_id: str) -> list[str]:
        return self._load().get(user_id, [])

    def remember(self, user_id: str, note: str) -> bool:
        note = " ".join(note.split()).strip()
        if not note:
            return False
        data = self._load()
        notes = data.setdefault(user_id, [])
        if note.casefold() in {item.casefold() for item in notes}:
            return False
        notes.append(note)
        self._save(data)
        return True

    def forget(self, user_id: str, query: str) -> list[str]:
        """Remove notes containing the supplied words and return removals."""
        words = set(re.findall(r"\w+", query.casefold()))
        if not words:
            return []
        data = self._load()
        existing = data.get(user_id, [])
        removed = [
            note
            for note in existing
            if words.issubset(set(re.findall(r"\w+", note.casefold())))
        ]
        if removed:
            data[user_id] = [note for note in existing if note not in removed]
            self._save(data)
        return removed

    def context(self, user_id: str) -> str:
        notes = self.notes(user_id)
        if not notes:
            return "No saved user memories."
        return "\n".join(f"- {note}" for note in notes)
