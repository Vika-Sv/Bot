from __future__ import annotations

import os
from collections import deque
from pathlib import Path

from serialization_demo.custom_string import CustomString
from serialization_demo.serializers import (
    collection_summary,
    custom_binary_deserialize_deque,
    custom_binary_deserialize_list,
    custom_binary_serialize_deque,
    custom_binary_serialize_list,
    customstring_list_from_json,
    customstring_list_from_xml,
    customstring_list_to_json,
    customstring_list_to_xml,
    pickle_deserialize,
    pickle_serialize,
)


DATA_DIR = Path("./out")
DATA_DIR.mkdir(exist_ok=True)


def demo_operations() -> None:
    s = CustomString("Привіт, світ!")
    print("Початкове значення:", s, "довжина=", s.length)
    print("Пошук підрядка 'світ':", s.find_substring("світ"))
    print("Вставка підрядка ' милий' після 'Привіт,':", s.insert_substring(7, " милий"))
    print("Заміна підрядка 'світ'->'Python':", s.replace_substring("світ", "Python"))


def demo_serialization_array() -> None:
    arr = [CustomString("alpha"), CustomString("beta"), CustomString("гамма")]

    # JSON
    json_text = customstring_list_to_json(arr)
    (DATA_DIR / "strings.json").write_text(json_text, encoding="utf-8")
    restored_json = customstring_list_from_json(json_text)

    # XML
    xml_text = customstring_list_to_xml(arr)
    (DATA_DIR / "strings.xml").write_text(xml_text, encoding="utf-8")
    restored_xml = customstring_list_from_xml(xml_text)

    # Pickle (binary)
    pkl_bytes = pickle_serialize(arr)
    (DATA_DIR / "strings.pkl").write_bytes(pkl_bytes)
    restored_pickle = pickle_deserialize(pkl_bytes)

    # Custom binary
    bin_bytes = custom_binary_serialize_list(arr)
    (DATA_DIR / "strings.bin").write_bytes(bin_bytes)
    restored_bin = custom_binary_deserialize_list(bin_bytes)

    print("Масив (список) після відновлення:")
    for label, items in (
        ("JSON", restored_json),
        ("XML", restored_xml),
        ("Pickle", restored_pickle),
        ("CustomBin", restored_bin),
    ):
        name, count, total = collection_summary(label, items)
        print(f"  {name}: count={count}, total_length={total}, values={[str(x) for x in items]}")


def demo_serialization_collection() -> None:
    q = deque([CustomString("one"), CustomString("two"), CustomString("три")])

    # Pickle for deque
    q_pickle = pickle_serialize(q)
    (DATA_DIR / "deque.pkl").write_bytes(q_pickle)
    q_restored_pickle = pickle_deserialize(q_pickle)

    # Custom binary for deque
    q_bin = custom_binary_serialize_deque(q)
    (DATA_DIR / "deque.bin").write_bytes(q_bin)
    q_restored_bin = custom_binary_deserialize_deque(q_bin)

    print("Колекція deque після відновлення:")
    for label, items in (
        ("Pickle", q_restored_pickle),
        ("CustomBin", q_restored_bin),
    ):
        name, count, total = collection_summary(label, items)
        print(f"  {name}: count={count}, total_length={total}, values={[str(x) for x in items]}")

    # Порівняння зі списком
    list_summary = collection_summary("List", list(q))
    deque_summary = collection_summary("Deque", q)
    print("Порівняння List vs Deque (кількість, сумарна довжина):", list_summary[1:], deque_summary[1:])


if __name__ == "__main__":
    demo_operations()
    print("\n=== Серіалізація масиву ===")
    demo_serialization_array()
    print("\n=== Серіалізація колекції (deque) ===")
    demo_serialization_collection()
