from __future__ import annotations


class RegisterFile:
    """Simple register file with eight general-purpose registers."""

    def __init__(self, count: int = 8):
        self._values = [0] * count

    def read(self, index: int) -> int:
        return self._values[index]

    def write(self, index: int, value: int) -> None:
        self._values[index] = value

    def snapshot(self) -> list[int]:
        return self._values.copy()
