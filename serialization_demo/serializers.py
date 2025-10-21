from __future__ import annotations

import io
import json
import pickle
import struct
import xml.etree.ElementTree as ET
from collections import deque
from typing import Iterable, List, Tuple

from .custom_string import CustomString


# ----------------------------- JSON ---------------------------------

def customstring_list_to_json(items: Iterable[CustomString]) -> str:
    return json.dumps([it.to_dict() for it in items], ensure_ascii=False, indent=2)


def customstring_list_from_json(data: str) -> List[CustomString]:
    raw = json.loads(data)
    return [CustomString.from_dict(x) for x in raw]


# ------------------------------ XML ---------------------------------

def customstring_list_to_xml(items: Iterable[CustomString]) -> str:
    root = ET.Element("CustomStrings")
    for it in items:
        e = ET.SubElement(root, "CustomString")
        v = ET.SubElement(e, "Value")
        v.text = it.value
        l = ET.SubElement(e, "Length")
        l.text = str(it.length)
    return ET.tostring(root, encoding="unicode")


def customstring_list_from_xml(xml_text: str) -> List[CustomString]:
    root = ET.fromstring(xml_text)
    items: List[CustomString] = []
    for e in root.findall("CustomString"):
        v = e.findtext("Value", default="")
        items.append(CustomString(v))
    return items


# ---------------------------- Pickle (binary) ------------------------

def pickle_serialize(obj: object) -> bytes:
    return pickle.dumps(obj, protocol=pickle.HIGHEST_PROTOCOL)


def pickle_deserialize(data: bytes):
    return pickle.loads(data)


# ------------------------- Custom binary format ----------------------
# Very simple: [count:u32][for each item: len:u32][utf-8 bytes]
# This works for a list of CustomString or deque[CustomString].

_U32 = struct.Struct("!I")


def _pack_utf8(buf: io.BufferedIOBase, s: str) -> None:
    raw = s.encode("utf-8")
    buf.write(_U32.pack(len(raw)))
    buf.write(raw)


def _unpack_utf8(buf: io.BufferedIOBase) -> str:
    size_raw = buf.read(_U32.size)
    if len(size_raw) != _U32.size:
        raise ValueError("Unexpected end of data while reading length")
    (n,) = _U32.unpack(size_raw)
    data = buf.read(n)
    if len(data) != n:
        raise ValueError("Unexpected end of data while reading bytes")
    return data.decode("utf-8")


def custom_binary_serialize_list(items: Iterable[CustomString]) -> bytes:
    items_list = list(items)
    with io.BytesIO() as b:
        b.write(_U32.pack(len(items_list)))
        for it in items_list:
            _pack_utf8(b, it.value)
        return b.getvalue()


def custom_binary_deserialize_list(data: bytes) -> List[CustomString]:
    with io.BytesIO(data) as b:
        size_raw = b.read(_U32.size)
        if len(size_raw) != _U32.size:
            raise ValueError("Corrupted data")
        (count,) = _U32.unpack(size_raw)
        items: List[CustomString] = []
        for _ in range(count):
            items.append(CustomString(_unpack_utf8(b)))
        return items


# -------------------- Collection (deque) helpers ---------------------

def custom_binary_serialize_deque(q: deque[CustomString]) -> bytes:
    # Same wire format as list
    return custom_binary_serialize_list(list(q))


def custom_binary_deserialize_deque(data: bytes) -> deque[CustomString]:
    return deque(custom_binary_deserialize_list(data))


def collection_summary(name: str, coll: Iterable[CustomString]) -> Tuple[str, int, int]:
    total_len = sum(x.length for x in coll)
    count = sum(1 for _ in coll)
    return (name, count, total_len)
