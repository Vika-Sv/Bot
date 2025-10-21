from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class CustomString:
    """Represents a string value and its length.

    Provides basic substring search, insertion, replacement, and
    string output operations to match the lab's topic (рядок: значення, довжина; пошук підрядка; вставка підрядка; заміна підрядка; виведення рядка).
    """

    value: str

    @property
    def length(self) -> int:
        return len(self.value)

    # Search for a substring and return first index or -1
    def find_substring(self, sub: str, start: int = 0) -> int:
        return self.value.find(sub, start)

    # Insert substring at index
    def insert_substring(self, index: int, sub: str) -> "CustomString":
        if index < 0 or index > len(self.value):
            raise IndexError("index out of range")
        new_value = self.value[:index] + sub + self.value[index:]
        return CustomString(new_value)

    # Replace first occurrence of old with new (optionally count)
    def replace_substring(self, old: str, new: str, count: int | None = None) -> "CustomString":
        if count is None:
            new_value = self.value.replace(old, new)
        else:
            new_value = self.value.replace(old, new, count)
        return CustomString(new_value)

    # Simple textual representation
    def __str__(self) -> str:  # printing
        return self.value

    # Serialization helpers for JSON/XML/custom
    def to_dict(self) -> dict[str, Any]:
        return {"value": self.value, "length": self.length}

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "CustomString":
        # length is derived, ignore if present
        return CustomString(value=str(data.get("value", "")))
