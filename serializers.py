from __future__ import annotations

import json
import pickle
import struct
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Iterable, List

from custom_string import CustomString


# ---------- Pickle (binary) ----------

def write_pickle_list(objects: List[CustomString], file_path: str | Path) -> None:
    with open(file_path, "wb") as f:
        pickle.dump(objects, f)


def read_pickle_list(file_path: str | Path) -> List[CustomString]:
    with open(file_path, "rb") as f:
        return pickle.load(f)


# ---------- JSON ----------

def write_json_list(objects: List[CustomString], file_path: str | Path) -> None:
    as_dicts = [o.to_dict() for o in objects]
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(as_dicts, f, ensure_ascii=False, indent=2)


def read_json_list(file_path: str | Path) -> List[CustomString]:
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return [CustomString.from_dict(d) for d in data]


# ---------- XML ----------

def write_xml_list(objects: List[CustomString], file_path: str | Path) -> None:
    root = ET.Element("CustomStrings")
    for obj in objects:
        root.append(obj.to_xml_element())
    tree = ET.ElementTree(root)
    tree.write(file_path, encoding="utf-8", xml_declaration=True)


def read_xml_list(file_path: str | Path) -> List[CustomString]:
    tree = ET.parse(file_path)
    root = tree.getroot()
    result: List[CustomString] = []
    for item_el in root.findall("CustomString"):
        result.append(CustomString.from_xml_element(item_el))
    return result


# ---------- Custom binary ----------
# File format:
#   magic: 5 bytes: b"CSTR\x01"
#   count: uint32 big-endian
#   repeated count times:
#       len_bytes: uint32 big-endian
#       utf8 bytes of value

MAGIC = b"CSTR\x01"


def write_custom_binary_list(objects: List[CustomString], file_path: str | Path) -> None:
    with open(file_path, "wb") as f:
        f.write(MAGIC)
        f.write(struct.pack(">I", len(objects)))
        for o in objects:
            encoded = o.value.encode("utf-8")
            f.write(struct.pack(">I", len(encoded)))
            f.write(encoded)


def read_custom_binary_list(file_path: str | Path) -> List[CustomString]:
    with open(file_path, "rb") as f:
        header = f.read(len(MAGIC))
        if header != MAGIC:
            raise ValueError("Invalid custom binary header")
        (count,) = struct.unpack(">I", f.read(4))
        result: List[CustomString] = []
        for _ in range(count):
            (size,) = struct.unpack(">I", f.read(4))
            data = f.read(size)
            result.append(CustomString(data.decode("utf-8")))
        return result


# ---------- Helpers for collections ----------

def write_json_from_iterable(values: Iterable[CustomString], file_path: str | Path) -> None:
    write_json_list(list(values), file_path)


def read_json_to_list(file_path: str | Path) -> List[CustomString]:
    return read_json_list(file_path)


def write_xml_from_iterable(values: Iterable[CustomString], file_path: str | Path) -> None:
    write_xml_list(list(values), file_path)


def read_xml_to_list(file_path: str | Path) -> List[CustomString]:
    return read_xml_list(file_path)


def write_custom_binary_from_iterable(values: Iterable[CustomString], file_path: str | Path) -> None:
    write_custom_binary_list(list(values), file_path)


def read_custom_binary_to_list(file_path: str | Path) -> List[CustomString]:
    return read_custom_binary_list(file_path)
