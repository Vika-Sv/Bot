from __future__ import annotations

from pathlib import Path
from typing import List, Set

from custom_string import CustomString
from serializers import (
    read_custom_binary_list,
    read_json_list,
    read_pickle_list,
    read_xml_list,
    write_custom_binary_list,
    write_json_list,
    write_pickle_list,
    write_xml_list,
)
import os
import pickle


OUT_DIR = Path("out")


def print_header(text: str) -> None:
    print("\n" + "=" * 80)
    print(text)
    print("=" * 80)


def show_list(title: str, items: List[CustomString]) -> None:
    print(title)
    for i, item in enumerate(items, start=1):
        print(f"  {i}. '{item.value}' (довжина: {item.length})")


def demo_class_operations() -> None:
    print_header("1) Клас 'CustomString' та операції")
    s = CustomString("Привіт, світе!")
    print(f"Початкове значення: '{s}', довжина: {s.length}")

    idx = s.find_substring("світе")
    print(f"Пошук підрядка 'світе' -> індекс: {idx}")

    s.insert_substring(" милий", 7)
    print(f"Після вставки на позицію 7: '{s}' (довжина: {s.length})")

    replaced = s.replace_substring("Привіт", "Вітаю")
    print(f"Заміна 'Привіт' на 'Вітаю' (замінили: {replaced}): '{s}'")


def make_sample_list() -> List[CustomString]:
    return [
        CustomString("Привіт, світ!"),
        CustomString("Рядок із підрядком"),
        CustomString("Ще один рядок"),
        CustomString("Підрядок тут"),
    ]


def demo_arrays() -> None:
    print_header("2-3) Серіалізація масиву об'єктів")
    strings = make_sample_list()
    show_list("Початковий масив:", strings)

    OUT_DIR.mkdir(exist_ok=True)

    # Pickle
    pickle_path = OUT_DIR / "strings_pickle.bin"
    write_pickle_list(strings, pickle_path)
    restored_pickle = read_pickle_list(pickle_path)
    show_list("Відновлено з Pickle:", restored_pickle)

    # JSON
    json_path = OUT_DIR / "strings.json"
    write_json_list(strings, json_path)
    restored_json = read_json_list(json_path)
    show_list("Відновлено з JSON:", restored_json)

    # XML
    xml_path = OUT_DIR / "strings.xml"
    write_xml_list(strings, xml_path)
    restored_xml = read_xml_list(xml_path)
    show_list("Відновлено з XML:", restored_xml)

    # Custom binary
    cbin_path = OUT_DIR / "strings.cbin"
    write_custom_binary_list(strings, cbin_path)
    restored_cbin = read_custom_binary_list(cbin_path)
    show_list("Відновлено з Custom Binary:", restored_cbin)

    print("\nПеревірка рівності (за значенням):")
    print("  JSON == original:", [s.value for s in strings] == [s.value for s in restored_json])
    print("  XML  == original:", [s.value for s in strings] == [s.value for s in restored_xml])
    print("  CBIN == original:", [s.value for s in strings] == [s.value for s in restored_cbin])
    print("  Pickle preserves types:", all(isinstance(x, CustomString) for x in restored_pickle))


def demo_collections() -> None:
    print_header("4) Серіалізація колекції (set) і порівняння з масивом")
    strings_set: Set[CustomString] = {
        CustomString("А"),
        CustomString("Б"),
        CustomString("В"),
        CustomString("А"),  # дубль прибирається завдяки set
    }
    print("Початковий набір (set):", {s.value for s in strings_set})

    # Pickle може напряму працювати з будь-якими колекціями
    set_pickle_path = OUT_DIR / "strings_set_pickle.bin"
    with open(set_pickle_path, "wb") as f:
        pickle.dump(strings_set, f)
    with open(set_pickle_path, "rb") as f:
        restored_set_pickle: Set[CustomString] = pickle.load(f)
    print("Відновлено set з Pickle:", {s.value for s in restored_set_pickle})

    # Для JSON/XML/CBIN – конвертуємо до списку під час запису і назад у set після читання
    json_set_path = OUT_DIR / "strings_set.json"
    write_json_list(sorted(list(strings_set), key=lambda s: s.value), json_set_path)
    restored_list_from_json = read_json_list(json_set_path)
    restored_set_from_json = {CustomString(s.value) for s in restored_list_from_json}
    print("Відновлено set з JSON:", {s.value for s in restored_set_from_json})

    xml_set_path = OUT_DIR / "strings_set.xml"
    write_xml_list(sorted(list(strings_set), key=lambda s: s.value), xml_set_path)
    restored_list_from_xml = read_xml_list(xml_set_path)
    restored_set_from_xml = {CustomString(s.value) for s in restored_list_from_xml}
    print("Відновлено set з XML:", {s.value for s in restored_set_from_xml})

    cbin_set_path = OUT_DIR / "strings_set.cbin"
    write_custom_binary_list(sorted(list(strings_set), key=lambda s: s.value), cbin_set_path)
    restored_list_from_cbin = read_custom_binary_list(cbin_set_path)
    restored_set_from_cbin = {CustomString(s.value) for s in restored_list_from_cbin}
    print("Відновлено set з Custom Binary:", {s.value for s in restored_set_from_cbin})

    print("\nПорівняння з масивом:")
    arr = list(strings_set)
    print("  У масиві порядок збережено, у set – ні.")
    print("  Розмір масиву:", len(arr), "| розмір set:", len(strings_set))


if __name__ == "__main__":
    demo_class_operations()
    demo_arrays()
    demo_collections()
    print("\nГотово. Файли створено у теці 'out'.")
