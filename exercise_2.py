#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Задание 2. Экспертная система (система управления счетами клиентов банка)
с графическим интерфейсом на основе библиотеки tkinter.
ФИО: Маричев Иван Сергеевич
"""
import tkinter as tk
from tkinter import scrolledtext

CLIENT_NAME = "Marichev"      # фамилия латиницей с большой буквы
INITIAL_SUM = 70202860        # ID студента

class Bank:
    """Экспертная система управления счетами клиентов банка."""

    def __init__(self):
        self.accounts = {CLIENT_NAME: INITIAL_SUM}

    def deposit(self, name, amount):
        self.accounts[name] = self.accounts.get(name, 0) + amount
        return "%s %d" % (name, self.accounts[name])

    def withdraw(self, name, amount):
        self.accounts[name] = self.accounts.get(name, 0) - amount
        return "%s %d" % (name, self.accounts[name])

    def balance(self, name=None):
        if name is None:
            return "\n".join("%s %d" % (k, v) for k, v in self.accounts.items())
        if name in self.accounts:
            return "%s %d" % (name, self.accounts[name])
        return "NO CLIENT"

    def transfer(self, name1, name2, amount):
        if name1 not in self.accounts:
            self.accounts[name1] = 0
        if name2 not in self.accounts:
            self.accounts[name2] = 0
        self.accounts[name1] -= amount
        self.accounts[name2] += amount
        return "%s %d\n    %s %d" % (name1, self.accounts[name1], name2, self.accounts[name2])

    def income(self, percent):
        result = []
        for name in list(self.accounts):
            if self.accounts[name] > 0:
                add = int(self.accounts[name] * percent / 100)
                self.accounts[name] += add
                result.append("%s %d" % (name, self.accounts[name]))
        return "\n".join(result)


class BankApp:
    """Графический интерфейс экспертной системы."""

    def __init__(self, root):
        self.root = root
        self.bank = Bank()
        root.title("Банк - управление счетами клиентов")
        root.geometry("720x560")

        tk.Label(root, text="Команды").pack(pady=(10, 0))
        self.cmd_text = scrolledtext.ScrolledText(root, height=8, width=80)
        self.cmd_text.pack(padx=10, pady=5)
        self.cmd_text.bind("<Return>", lambda e: self.calculate())

        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=5)
        tk.Button(btn_frame, text="Расчёт", width=14, command=self.calculate).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Очистить поля", width=14, command=self.clear_fields).pack(side="left", padx=5)

        tk.Label(root, text="Имя файла").pack()
        self.file_entry = tk.Entry(root, width=60)
        self.file_entry.pack(padx=10, pady=5)
        self.file_entry.bind("<Shift-Return>", lambda e: self.load_file())

        tk.Button(root, text="Загрузить", width=14, command=self.load_file).pack(pady=2)

        tk.Label(root, text="Результат").pack(pady=(10, 0))
        self.out_text = scrolledtext.ScrolledText(root, height=12, width=80)
        self.out_text.pack(padx=10, pady=5)

    def format_result(self, command, res):
        return "%s\n    %s\n>>>" % (command, res.replace("\n", "\n    "))

    def calculate(self):
        commands = self.cmd_text.get("1.0", "end").strip().splitlines()
        output = []
        for cmd in commands:
            cmd = cmd.strip()
            if not cmd:
                continue
            parts = cmd.split()
            op = parts[0].upper()
            try:
                if op == "DEPOSIT":
                    res = self.bank.deposit(parts[1], int(parts[2]))
                elif op == "WITHDRAW":
                    res = self.bank.withdraw(parts[1], int(parts[2]))
                elif op == "BALANCE":
                    res = self.bank.balance(parts[1] if len(parts) > 1 else None)
                elif op == "TRANSFER":
                    res = self.bank.transfer(parts[1], parts[2], int(parts[3]))
                elif op == "INCOME":
                    res = self.bank.income(int(parts[1]))
                else:
                    output.append(self.format_result(cmd, "ОШИБКА: неизвестная команда"))
                    continue
                output.append(self.format_result(cmd, res))
            except (IndexError, ValueError):
                output.append(self.format_result(cmd, "ОШИБКА: %s" % cmd))
                break
        self.out_text.delete("1.0", "end")
        self.out_text.insert("1.0", "\n".join(output))

    def load_file(self):
        name = self.file_entry.get().strip()
        if not name:
            return
        try:
            with open(name, "r", encoding="utf-8") as f:
                self.cmd_text.delete("1.0", "end")
                self.cmd_text.insert("1.0", f.read())
        except OSError as e:
            self.out_text.delete("1.0", "end")
            self.out_text.insert("1.0", "ОШИБКА: не удалось открыть файл %s" % name)

    def clear_fields(self):
        # Очистка полей ввода/вывода без потери банковской информации
        self.cmd_text.delete("1.0", "end")
        self.out_text.delete("1.0", "end")


if __name__ == "__main__":
    root = tk.Tk()
    app = BankApp(root)
    root.mainloop()