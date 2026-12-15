#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Задание 1. Работа с наборами данных без графического интерфейса.
ФИО: Маричев Иван Сергеевич
Программа загружает файл resourse_1.txt и выводит слова с частотами,
отсортированные по убыванию частоты, при равенстве - лексикографически.
По умолчанию результат пишется в result_1.txt, при аргументе -c - в консоль.
"""
import sys
import re
from collections import Counter

INPUT_FILE = "resourse_1.txt"
OUTPUT_FILE = "result_1.txt"


def read_words(path):
    """Читает файл и возвращает список слов строчными буквами."""
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    # Знаки препинания не учитываются
    words = re.findall(r"[^\W\d_]+", text.lower())
    return words


def main():
    to_console = "-c" in sys.argv[1:]

    words = read_words(INPUT_FILE)
    counter = Counter(words)
    # Список кортежей (частота, слово); сортировка сначала по частоте (по убыванию),
    # затем по слову (по возрастанию, лексикографически)
    items = sorted(counter.items(), key=lambda x: (-x[1], x[0]))

    lines = ["%s %d" % (word, freq) for word, freq in items]

    if to_console:
        print("\n".join(lines))
    else:
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        print("Результат сохранён в файл %s" % OUTPUT_FILE)


if __name__ == "__main__":
    main()