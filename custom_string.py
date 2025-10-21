from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import xml.etree.ElementTree as ET


@dataclass(eq=True)
class CustomString:
    value: str

    def __post_init__(self) -> None:
        if not isinstance(self.value, str):
            raise TypeError("value must be a string")

    @property
    def length(self) -> int:
        return len(self.value)

    def find_substring(self, substring: str) -> int:
        if not isinstance(substring, str):
            raise TypeError("substring must be a string")
        return self.value.find(substring)

    def insert_substring(self, substring: str, index: int) -> None:
        if not isinstance(substring, str):
            raise TypeError("substring must be a string")
        if not isinstance(index, int):
            raise TypeError("index must be an integer")
        if index < 0 or index > len(self.value):
            raise ValueError("index out of bounds")
        self.value = self.value[:index] + substring + self.value[index:]

    def replace_substring(self, old: str, new: str, count: int | None = None) -> int:
        if not isinstance(old, str) or not isinstance(new, str):
            raise TypeError("old and new must be strings")
        if count is not None and (not isinstance(count, int) or count < 0):
            raise ValueError("count must be a non-negative integer or None")
        max_replacements = self.value.count(old)
        replacements_to_make = max_replacements if count is None else min(count, max_replacements)
        # If count is None, replace all occurrences; otherwise limit to count
        self.value = self.value.replace(old, new) if count is None else self.value.replace(old, new, count)
        return replacements_to_make

    def __str__(self) -> str:  # printing convenience
        return self.value

    def __hash__(self) -> int:
        # Hash by value to allow usage in sets. Do not mutate while in a set.
        return hash(self.value)

    # ---- Serialization helpers ----
    def to_dict(self) -> dict[str, Any]:
        return {"value": self.value, "length": self.length}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CustomString":
        return cls(value=str(data["value"]))

    def to_xml_element(self) -> ET.Element:
        element = ET.Element("CustomString")
        value_el = ET.SubElement(element, "value")
        value_el.text = self.value
        length_el = ET.SubElement(element, "length")
        length_el.text = str(self.length)
        return element

    @classmethod
    def from_xml_element(cls, element: ET.Element) -> "CustomString":
        value_el = element.find("value")
        if value_el is None or value_el.text is None:
            raise ValueError("Invalid XML: missing value")
        return cls(value=value_el.text)
