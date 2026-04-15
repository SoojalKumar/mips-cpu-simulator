from __future__ import annotations

from pathlib import Path


class Memory:
    """Word-addressable memory backing lw/sw instructions."""

    def __init__(self, size_words: int = 1024):
        self._values = [0] * size_words

    def load_from_file(self, path: Path) -> None:
        for index, line in enumerate(path.read_text(encoding="utf-8").splitlines()):
            if index >= len(self._values):
                break
            stripped = line.strip()
            if stripped:
                self._values[index] = int(stripped)

    def read_word(self, byte_address: int) -> int:
        index = byte_address // 4
        self._validate_index(index)
        return self._values[index]

    def write_word(self, byte_address: int, value: int) -> None:
        index = byte_address // 4
        self._validate_index(index)
        self._values[index] = value

    def dump(self) -> list[int]:
        return self._values.copy()

    def _validate_index(self, index: int) -> None:
        if index < 0 or index >= len(self._values):
            raise IndexError(f"Memory access out of bounds at word index {index}.")
