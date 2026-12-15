#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Пример функций очистки данных от "цифрового мусора" и проверки корректности ввода.
Используется в отчёте для иллюстрации алгоритмов обработки данных.
"""
import re


def is_integer(s):
    """Проверка, что строка - целое число."""
    if not isinstance(s, str):
        return False
    s = s.strip()
    pattern = r"^[+-]?\d+$"
    return re.fullmatch(pattern, s) is not None


def in_range(value, low, high):
    """Проверка входа числа в диапазон [low, high]."""
    try:
        v = float(value)
    except (TypeError, ValueError):
        return False
    return low <= v <= high


def only_digits_clean(text):
    """Очистка текста: оставляем только цифры и пробелы (убираем 'мусор')."""
    return re.sub(r"[^\d\s]", "", text)


def remove_duplicates(items):
    """Удаление повторяющихся элементов с сохранением порядка."""
    seen = set()
    out = []
    for it in items:
        if it not in seen:
            seen.add(it)
            out.append(it)
    return out


def normalize_text(text):
    """Приведение текста к нижнему регистру, удаление знаков препинания."""
    return re.sub(r"[^\w\s]", "", text.lower())


if __name__ == "__main__":
    # Демонстрация работы функций очистки
    tests_int = ["123", "  -45 ", "3.14", "abc", "12a", "007"]
    for t in tests_int:
        print("is_integer(%r) = %s" % (t, is_integer(t)))

    print("in_range(5, 1, 10) =", in_range(5, 1, 10))
    print("in_range(15, 1, 10) =", in_range(15, 1, 10))
    print("in_range('abc', 1, 10) =", in_range("abc", 1, 10))

    print("only_digits_clean('a1b2c3') =", only_digits_clean("a1b2c3"))
    print("remove_duplicates([1,2,2,3,3,3]) =", remove_duplicates([1, 2, 2, 3, 3, 3]))
    print("normalize_text('Привет, МИР!') =", normalize_text("Привет, МИР!"))