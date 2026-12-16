#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Задание 3. Аналитическая система - калькулятор со стандартным и расширенным
функционалом с графическим интерфейсом на tkinter.
ФИО: Маричев Иван Сергеевич
ID: 70202860

Расчёт параметров:
- Рекурсивная сумма цифр ID: 7+0+2+0+2+8+6+0=25 -> 2+5=7. Дисплей: 2+7=9 строк.
- Сумма последних трёх цифр ID: 8+6+0=14 -> 1+4=5. Ячеек памяти: 5.
- Буква фамилии «М»: доп. функции sinh, mod, y√x, lg10.
"""
import math
import re
import tkinter as tk

DISPLAY_ROWS = 9      # строк многострочного дисплея
MEMORY_CELLS = 5      # количество ячеек памяти


class Calculator:
    """Аналитическая система-калькулятор."""

    def __init__(self, root):
        self.root = root
        self.root.title("Калькулятор (Маричев И.С.)")

        # Память из нескольких ячеек; активная ячейка выбирается кнопками M1..M5
        self.memory = [0.0] * MEMORY_CELLS
        self.mem_index = 0               # номер активной ячейки памяти (0..4)
        self.expression = []             # история операций и чисел
        self.current_line = ""

        # --- Многострочный дисплей ---
        wrap = tk.Frame(self.root)
        wrap.grid(row=0, column=0, columnspan=8, padx=5, pady=5, sticky="we")
        self.display = tk.Text(wrap, height=DISPLAY_ROWS, width=42,
                               state="disabled", font=("Consolas", 12),
                               wrap="none", bg="white", fg="black")
        self.display.pack(side="left", fill="both", expand=True)
        sb = tk.Scrollbar(wrap, orient="vertical", command=self.display.yview)
        sb.pack(side="right", fill="y")
        self.display.config(yscrollcommand=sb.set)

        # --- Панель памяти ---
        mem = tk.Frame(self.root)
        mem.grid(row=1, column=0, columnspan=8, sticky="we", padx=5, pady=2)
        tk.Label(mem, text="Память:").pack(side="left")
        self.mem_buttons = []
        for i in range(MEMORY_CELLS):
            b = tk.Button(mem, text="M%d" % (i + 1), width=3, relief="raised",
                          command=lambda idx=i: self.select_mem(idx))
            b.pack(side="left", padx=2)
            self.mem_buttons.append(b)
        self.mem_values = []
        for i in range(MEMORY_CELLS):
            lbl = tk.Label(mem, text="0", width=9, relief="sunken",
                           font=("Consolas", 10), bg="white")
            lbl.pack(side="left", padx=2)
            self.mem_values.append(lbl)
        self.refresh_mem_panel()

        # --- Кнопки стандартного режима ---
        standard_buttons = [
            ("7", 2, 0), ("8", 2, 1), ("9", 2, 2), ("/", 2, 3),
            ("C", 2, 4), ("CE", 2, 5),
            ("4", 3, 0), ("5", 3, 1), ("6", 3, 2), ("*", 3, 3),
            ("sqrt", 3, 4), ("neg", 3, 5),
            ("1", 4, 0), ("2", 4, 1), ("3", 4, 2), ("-", 4, 3),
            ("MS", 4, 4), ("MR", 4, 5),
            ("0", 5, 0), (".", 5, 1), ("=", 5, 2), ("+", 5, 3),
            ("M+", 5, 4), ("M-", 5, 5),
            ("MC", 6, 4), ("(", 6, 0), (")", 6, 1),
        ]
        for text, r, c in standard_buttons:
            tk.Button(self.root, text=text, width=6, height=2,
                      command=lambda t=text: self.click(t)).grid(row=r, column=c, padx=2, pady=2)

        # --- Кнопка перехода в расширенный режим ---
        self.mode = "standard"
        self.expand_btn = tk.Button(self.root, text="Расширенный", command=self.toggle_mode)
        self.expand_btn.grid(row=7, column=0, columnspan=4, padx=2, pady=2, sticky="ew")

        self.extended = []

    # ------------------ память ------------------
    def select_mem(self, idx):
        self.mem_index = idx
        for i, b in enumerate(self.mem_buttons):
            b.config(relief="sunken" if i == idx else "raised")

    def refresh_mem_panel(self):
        for i in range(MEMORY_CELLS):
            v = self.memory[i]
            self.mem_values[i].config(text=self.fmt(v))

    @staticmethod
    def fmt(v):
        if isinstance(v, float) and v.is_integer():
            return str(int(v))
        return str(v)

    # ------------------ экран / ввод ------------------
    def log(self, text):
        """Выводит строку на многострочный дисплей."""
        self.display.config(state="normal")
        self.display.insert("end", text + "\n")
        self.display.see("end")
        self.display.config(state="disabled")

    def clear_display(self):
        self.display.config(state="normal")
        self.display.delete("1.0", "end")
        self.display.config(state="disabled")

    def to_num(self):
        try:
            return float(self.current_line)
        except ValueError:
            return 0.0

    def _append_digit(self, ch):
        if ch == ".":
            if "." in self.current_line:
                return
            if self.current_line == "":
                self.current_line = "0"
        self.current_line += ch
        self.log(ch)

    # ------------------ вычисление ------------------
    @staticmethod
    def _tokenize(parts):
        """Разбивает список фрагментов выражения на числа и операторы."""
        s = " ".join(parts)
        return re.findall(r"[-+*/()]|\d+\.?\d*|\.\d+", s)

    def _eval_tokens(self, toks):
        pos = 0

        def peek():
            return toks[pos] if pos < len(toks) else None

        def parse_unary():
            nonlocal pos
            if peek() == "-":
                pos += 1
                return -parse_unary()
            if peek() == "+":
                pos += 1
                return parse_unary()
            if peek() == "(":
                pos += 1
                val = parse_expr()
                if peek() == ")":
                    pos += 1
                return val
            tok = peek()
            if tok is None:
                raise ValueError
            pos += 1
            return float(tok)

        def parse_term():
            nonlocal pos
            val = parse_unary()
            while peek() in ("*", "/"):
                op = peek()
                pos += 1
                rhs = parse_unary()
                if op == "/" and rhs == 0:
                    raise ZeroDivisionError
                val = val * rhs if op == "*" else val / rhs
            return val

        def parse_expr():
            nonlocal pos
            val = parse_term()
            while peek() in ("+", "-"):
                op = peek()
                pos += 1
                rhs = parse_term()
                val = val + rhs if op == "+" else val - rhs
            return val

        return parse_expr()

    def compute(self):
        parts = self.expression[:]
        if self.current_line:
            parts.append(self.current_line)
        self.current_line = ""
        try:
            toks = self._tokenize(parts)
            if not toks:
                return
            val = self._eval_tokens(toks)
            res = self.fmt(val)
            self.expression = []
            self.log("= " + res)
            self.current_line = res
        except (ValueError, IndexError):
            self.log("Ошибка в выражении")
        except ZeroDivisionError:
            self.log("Ошибка: деление на 0")

    def compute_single(self, func):
        try:
            v = func(self.to_num())
            self.current_line = self.fmt(v)
            self.log("= " + self.current_line)
        except (ValueError, ZeroDivisionError):
            self.log("Ошибка вычисления")

    # ------------------ обработка нажатий ------------------
    def click(self, t):
        if t in "0123456789.":
            self._append_digit(t)
        elif t in "+-*/(" or t == ")":
            if t == "(":
                # открытие скобки начинает новое подвыражение
                self.expression.append(t)
            elif t == ")":
                self.expression.append(self.current_line or "0")
                self.expression.append(t)
                self.current_line = ""
            else:
                if not self.expression or self.expression[-1] != ")":
                    self.expression.append(self.current_line or "0")
                self.expression.append(t)
                self.current_line = ""
            self.log(" " + t if t in "+-*/" else t)
        elif t == "=":
            self.compute()
        elif t == "C":
            self.expression = []; self.current_line = ""
            self.clear_display()
        elif t == "CE":
            self.current_line = ""
        elif t == "neg":
            if self.current_line.startswith("-"):
                self.current_line = self.current_line[1:]
            else:
                self.current_line = "-" + self.current_line
            self.log("neg -> " + self.current_line)
        elif t == "sqrt":
            self.log("sqrt")
            self.compute_single(math.sqrt)
        # память
        elif t == "MS":
            self.memory[self.mem_index] = self.to_num()
            self.log("MS M%d" % (self.mem_index + 1))
        elif t == "MR":
            self.current_line = self.fmt(self.memory[self.mem_index])
            self.log("MR M%d = " % (self.mem_index + 1) + self.current_line)
        elif t == "M+":
            self.memory[self.mem_index] += self.to_num()
            self.log("M+ M%d" % (self.mem_index + 1))
        elif t == "M-":
            self.memory[self.mem_index] -= self.to_num()
            self.log("M- M%d" % (self.mem_index + 1))
        elif t == "MC":
            for i in range(MEMORY_CELLS):
                self.memory[i] = 0.0
            self.log("MC")
        elif t in self.extended_functions():
            self.run_extended(t)
        self.refresh_mem_panel()

    def extended_functions(self):
        return ["sinh", "mod", "yrt", "lg10"]

    def run_extended(self, t):
        try:
            if t == "sinh":
                v = math.sinh(self.to_num())
            elif t == "mod":
                vals = [float(x) for parts in self.expression if isinstance(parts, str)
                        and parts not in "+-*/()" for x in re.findall(r"-?\d+\.?\d*", parts)]
                if self.current_line:
                    vals.append(self.to_num())
                if len(vals) >= 2:
                    a, b = vals[-2], vals[-1]
                else:
                    a, b = 1, (vals[-1] if vals else 0)
                v = a % b if b != 0 else 0
            elif t == "yrt":
                # y√x: корень степени y из x (x - текущее значение, y - предыдущее)
                vals = [float(x) for parts in self.expression if isinstance(parts, str)
                        and parts not in "+-*/()" for x in re.findall(r"-?\d+\.?\d*", parts)]
                if self.current_line:
                    vals.append(self.to_num())
                x = vals[-1] if vals else 0
                y = vals[-2] if len(vals) >= 2 else 2
                v = math.pow(x, 1.0 / y) if y != 0 and x >= 0 else 0
            elif t == "lg10":
                x = self.to_num()
                v = math.log10(x) if x > 0 else float("nan")
            else:
                return
            self.current_line = self.fmt(v)
            self.log(t + " = " + self.current_line)
        except (ValueError, ZeroDivisionError, IndexError):
            self.log("Ошибка вычисления")

    def toggle_mode(self):
        if self.mode == "standard":
            self.mode = "extended"
            self.expand_btn.config(text="Обычный")
            specs = [("sinh", 2, 6), ("mod", 3, 6), ("y√x", 4, 6), ("lg10", 5, 6)]
            self.extended = []
            for text, r, c in specs:
                b = tk.Button(self.root, text=text, width=6, height=2,
                              command=lambda t=text: self.click(t))
                b.grid(row=r, column=c, padx=2, pady=2)
                self.extended.append(b)
        else:
            self.mode = "standard"
            self.expand_btn.config(text="Расширенный")
            for b in self.extended:
                b.destroy()
            self.extended = []


if __name__ == "__main__":
    root = tk.Tk()
    app = Calculator(root)
    root.mainloop()