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
import tkinter as tk

DISPLAY_ROWS = 9      # строк многострочного дисплея
MEMORY_CELLS = 5      # количество ячеек памяти


class Calculator:
    """Аналитическая система-калькулятор."""

    def __init__(self, root):
        self.root = root
        self.root.title("Калькулятор (Маричев И.С.)")

        # Память состоит из нескольких ячеек
        self.memory = [0.0] * MEMORY_CELLS
        self.expression = []          # история операций и чисел
        self.pending = None           # (число, оператор)

        # --- Многострочный дисплей ---
        self.display = tk.Text(self.root, height=DISPLAY_ROWS, width=30,
                               state="disabled", font=("Consolas", 12))
        self.display.grid(row=0, column=0, columnspan=6, padx=5, pady=5, sticky="we")
        self.current_line = ""

        # --- Кнопки стандартного режима ---
        standard_buttons = [
            ("7", 1, 0), ("8", 1, 1), ("9", 1, 2), ("/", 1, 3),
            ("C", 1, 4), ("CE", 1, 5),
            ("4", 2, 0), ("5", 2, 1), ("6", 2, 2), ("*", 2, 3),
            ("sqrt", 2, 4), ("neg", 2, 5),
            ("1", 3, 0), ("2", 3, 1), ("3", 3, 2), ("-", 3, 3),
            ("MS", 3, 4), ("MR", 3, 5),
            ("0", 4, 0), (".", 4, 1), ("=", 4, 2), ("+", 4, 3),
            ("M+", 4, 4), ("MC", 4, 5),
        ]
        for text, r, c in standard_buttons:
            tk.Button(self.root, text=text, width=5, height=2,
                      command=lambda t=text: self.click(t)).grid(row=r, column=c, padx=2, pady=2)

        # --- Кнопка перехода в расширенный режим ---
        self.mode = "standard"
        self.expand_btn = tk.Button(self.root, text="Расширенный", command=self.toggle_mode)
        self.expand_btn.grid(row=5, column=0, columnspan=3, padx=2, pady=2, sticky="ew")

        self.extended = []     # расширенные кнопки (помещаются при переключении)

    def log(self, text):
        """Выводит строку на многострочный дисплей."""
        self.display.config(state="normal")
        self.display.insert("end", text + "\n")
        self.display.see("end")
        self.display.config(state="disabled")

    def set_main(self, text):
        """Устанавливает текущую строку дисплея (текущее число)."""
        self.log(text)

    def click(self, t):
        if t in "0123456789.":
            self.current_line += t
            self.log(t)
        elif t in "+-*/":
            self.expression.append(self.current_line or "0")
            self.expression.append(t)
            self.current_line = ""
            self.log(" " + t)
        elif t == "=":
            self.compute()
        elif t == "C":
            self.expression = []; self.current_line = ""; self.pending = None
            self.display.config(state="normal"); self.display.delete("1.0", "end")
            self.display.config(state="disabled")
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
            self.memory[0] = self.to_num()
            self.log("MS")
        elif t == "MR":
            self.current_line = str(self.memory[0]); self.log("MR " + self.current_line)
        elif t == "M+":
            self.memory[0] += self.to_num(); self.log("M+")
        elif t == "MC":
            for i in range(MEMORY_CELLS): self.memory[i] = 0.0
            self.log("MC")
        elif t in self.extended_functions():
            self.run_extended(t)

    def extended_functions(self):
        return ["sinh", "mod", "yrt", "lg10"]

    def to_num(self):
        try:
            return float(self.current_line)
        except ValueError:
            return 0.0

    def compute(self):
        expr = self.expression[:]
        if self.current_line:
            expr.append(self.current_line)
        self.current_line = ""
        try:
            # Безопасный расчёт по списку операторов (два уровня приоритета)
            # Упрощение: вычисляем последовательно
            nums = []
            ops = []
            for x in expr:
                if x in "+-*/":
                    ops.append(x)
                else:
                    nums.append(float(x))
            val = nums[0]
            for op, num in zip(ops, nums[1:]):
                if op == "+": val += num
                elif op == "-": val -= num
                elif op == "*": val *= num
                elif op == "/":
                    if num == 0:
                        self.log("Ошибка: деление на 0")
                        return
                    val /= num
            # округляем к целому представлению дробной части
            if float(val).is_integer():
                res = str(int(val))
            else:
                res = str(val)
            self.expression = []
            self.log("= " + res)
            self.current_line = res
        except (IndexError, ValueError, ZeroDivisionError):
            self.log("Ошибка в выражении")

    def compute_single(self, func):
        try:
            v = func(self.to_num())
            self.current_line = str(v) if not float(v).is_integer() else str(int(v))
            self.log("= " + self.current_line)
        except (ValueError, ZeroDivisionError):
            self.log("Ошибка вычисления")

    def run_extended(self, t):
        try:
            if t == "sinh":
                v = math.sinh(self.to_num())
            elif t == "mod":
                # имеет смысл для двух чисел; берём остаток от деления 1-го на 2-й из выражения
                vals = [float(x) for x in self.expression if x not in "+-*/"]
                a = self.to_num() if self.current_line else (vals[-1] if vals else 0)
                b = vals[-2] if len(vals) >= 2 else 1
                v = b % a
            elif t == "yrt":
                # y√x: корень степени y из x
                vals = [float(x) for x in self.expression if x not in "+-*/"]
                y = self.to_num() if self.current_line else (vals[-1] if vals else 2)
                x = vals[-2] if len(vals) >= 2 else y
                v = math.pow(float(x), 1.0 / float(y)) if float(y) != 0 else 0
            elif t == "lg10":
                v = math.log10(self.to_num())
            else:
                return
            self.current_line = str(v) if not float(v).is_integer() else str(int(v))
            self.log(t + " = " + self.current_line)
        except (ValueError, ZeroDivisionError, IndexError):
            self.log("Ошибка вычисления")

    def toggle_mode(self):
        if self.mode == "standard":
            self.mode = "extended"
            self.expand_btn.config(text="Обычный")
            specs = [("sinh", 1, 6), ("mod", 2, 6), ("y√x", 3, 6), ("lg10", 4, 6),
                     ("M+", 1, 7), ("M-", 2, 7), ("MS", 3, 7), ("MR", 4, 7)]
            self.extended = []
            for text, r, c in specs:
                b = tk.Button(self.root, text=text, width=5, height=2,
                              command=lambda t=text: self.ext_click(t))
                b.grid(row=r, column=c, padx=2, pady=2)
                self.extended.append(b)
        else:
            self.mode = "standard"
            self.expand_btn.config(text="Расширенный")
            for b in self.extended:
                b.destroy()
            self.extended = []

    def ext_click(self, t):
        if t == "M-":
            self.memory[0] -= self.to_num(); self.log("M-")
        elif t.startswith("M+"):
            self.memory[int(t[1]) if len(t) > 1 else 0] += self.to_num(); self.log(t)
        elif t == "MS":
            self.memory[0] = self.to_num(); self.log("MS")
        elif t == "MR":
            self.current_line = str(self.memory[0]); self.log("MR " + self.current_line)
        else:
            self.run_extended(t)


if __name__ == "__main__":
    root = tk.Tk()
    app = Calculator(root)
    root.mainloop()