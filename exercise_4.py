#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Задание 4. Модифицированная задача о Ханойских башнях.
ФИО: Маричев Иван Сергеевич
ID: 70202860

8 шпинделей (8...1 слева направо). Диски: цифры ID - 7,0,2,0,2,8,6,0.
Диаметр диска = M*10+N (M - шпиндель, N - номер сверху вниз).
Правила:
 а) одна итерация - один диск;
 б) диск кладётся только на больший диск или на пустой шпиндель;
 в) со шпинделя 8 - только на 7 и 6;
 г) со шпинделя 1 - только на 2 и 3;
 д) со шпинделей 2..7 - только на два соседних шпинделя.
Цель: собрать все диски на шпинделе 1.

Решатель: детерминированная сборка снизу вверх. Для каждого диска по порядку
от самого большого к самому малому гарантируется, что к моменту его переноса
на шпиндель 1 над ним больше нет меньших дисков и шпиндель 1 свободен от
меньших дисков. При невозможности положить диск по пути меньшие диски
временно размещаются на свободных шпинделях. Алгоритм завершается, так как
каждый перенос приближает к цели и число запасных пустых шпинделей позволяет
избежать зацикливания.
"""
import random
import tkinter as tk
from tkinter import messagebox

ID = "70202860"
PEGS = 8
SPINDLE_DIGITS = [int(c) for c in ID]


def neighbors(peg):
    if peg == 1:
        return [2, 3]
    if peg == 8:
        return [7, 6]
    return [peg - 1, peg + 1]


def dist_table():
    from collections import deque
    D = {}
    for s in range(1, PEGS + 1):
        dd = {s: 0}
        q = deque([s])
        while q:
            c = q.popleft()
            for n in neighbors(c):
                if n not in dd:
                    dd[n] = dd[c] + 1
                    q.append(n)
        D[s] = dd
    return D


def path_between(src, dst, D):
    """Кратчайший путь по соседним шпинделям."""
    if src == dst:
        return []
    from collections import deque
    par = {src: None}
    q = deque([src])
    while q:
        c = q.popleft()
        if c == dst:
            break
        for n in neighbors(c):
            if n not in par:
                par[n] = c
                q.append(n)
    if dst not in par:
        return []
    rev = []
    cur = dst
    while cur is not None and cur != src:
        rev.append(cur)
        cur = par[cur]
    return rev[::-1]


class HanoiGame:
    def __init__(self):
        self.start_disk_peg = self.build_start()
        self.D = dist_table()
        self.stacks = {}
        for d, p in self.start_disk_peg.items():
            self.stacks.setdefault(p, []).append(d)
        for p in list(self.stacks):
            self.stacks[p].sort()
        self.best_path = []
        self.build_solution()
        self.total_iter = len(self.best_path)

    def build_start(self):
        disks = {}
        did = 0
        for peg in range(1, PEGS + 1):
            for n in range(1, SPINDLE_DIGITS[PEGS - peg] + 1):
                did += 1
                disks[did] = peg
        return disks

    def peg_of(self, d):
        for p, arr in self.stacks.items():
            if d in arr:
                return p
        return None

    def top(self, p):
        arr = self.stacks.get(p)
        return arr[-1] if arr else None

    def can_place(self, p, d):
        t = self.top(p)
        return t is None or t > d

    def take(self, d, p):
        arr = self.stacks[p]
        if arr[-1] != d:
            raise RuntimeError("диск %d не на вершине %d" % (d, p))
        arr.pop()
        if not arr:
            del self.stacks[p]

    def put(self, d, p):
        self.stacks.setdefault(p, []).append(d)
        self.stacks[p].sort()

    def move_one(self, d, src, dst):
        if src == dst:
            return
        assert self.top(src) == d, (d, src)
        assert self.can_place(dst, d), (d, dst)
        self.take(d, src)
        self.put(d, dst)
        self.best_path.append((d, src, dst))

    def free_buffers(self, d):
        """Список шпинделей (не занятых крупнее d и годных) для временного размещения d."""
        res = []
        for p in range(1, PEGS + 1):
            t = self.top(p)
            if t is None or t > d:
                res.append(p)
        return res

    def move_out(self, d, src, dst, depth=0):
        """Вынести диск d с src на dst, предварительно убирая блокеры.
        Рекурсивная вспомогательная операция, гарантированно завершающаяся
        благодаря ограничению глубины и выбору буферов, отличных от пути."""
        if depth > 4000 or src == dst or self.peg_of(d) != src:
            return
        # освобождаем диск d сверху
        while self.top(src) != d:
            blk = self.top(src)
            buf = self.pick_buffer(blk, avoid=[src])
            if buf is None:
                buf = self.pick_buffer(blk, avoid=[])
            self.move_out(blk, src, buf, depth + 1)
        # теперь d - вершина src; перемещаем по пути к dst
        for nxt in self.path_to(src, dst):
            while True:
                if self.top(src) != d:
                    break
                if self.can_place(nxt, d):
                    self.move_one(d, src, nxt)
                    src = nxt
                    break
                else:
                    blk = self.top(nxt)
                    buf = self.pick_buffer(blk, avoid=[nxt, src])
                    if buf is None:
                        buf = self.pick_buffer(blk, avoid=[nxt])
                    self.move_out(blk, nxt, buf, depth + 1)

    def path_to(self, src, dst):
        return path_between(src, dst, self.D)

    def pick_buffer(self, d, avoid):
        """Шпиндель, на который можно положить d, не из avoid."""
        for p in range(1, PEGS + 1):
            if p in avoid:
                continue
            if self.can_place(p, d):
                return p
        return None

    def carry(self, d, src, dst):
        self.move_out(d, src, dst)

    def build_solution(self):
        disks = sorted(self.start_disk_peg, reverse=True)
        for d in disks:
            src = self.peg_of(d)
            if src == 1:
                continue
            # 1) очистить диск d сверху -> move_out сам это сделает
            # 2) очистить шпиндель 1 от меньших дисков
            guard = 0
            while self.top(1) is not None and self.top(1) < d and guard < 20000:
                guard += 1
                blk = self.top(1)
                buf = self.pick_buffer(blk, avoid=[1])
                if buf is None:
                    buf = self.pick_buffer(blk, avoid=[])
                self.move_out(blk, 1, buf)
            # 3) перенести d на 1
            self.move_out(d, src, 1)
        for d in disks:
            assert self.peg_of(d) == 1, "диск %d не собран" % d


class HanoiApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Ханойские башни (Маричев И.С.)")
        self.game = HanoiGame()
        self.total_iter = self.game.total_iter
        self.current = 0

        self.canvas = tk.Canvas(root, width=920, height=430, bg="white")
        self.canvas.pack(padx=10, pady=10)

        f = tk.Frame(root)
        f.pack()
        tk.Button(f, text="Начало", command=lambda: self.show(0)).pack(side="left", padx=5)
        tk.Button(f, text="Окончание", command=lambda: self.show(self.total_iter)).pack(side="left", padx=5)

        pf = tk.Frame(root)
        pf.pack(pady=5)
        self.entries = []
        for p in ["70", "20", "28", "60"]:
            e = tk.Entry(pf, width=6)
            e.insert(0, p)
            e.pack(side="left", padx=8)
            self.entries.append(e)
            b = tk.Button(pf, text="Показать", command=lambda i=len(self.entries) - 1: self.show_pct(i))
            b.pack(side="left", padx=2)

        self.label = tk.Label(root, text="Итерация 0", font=("Arial", 12))
        self.label.pack(pady=5)
        self.show(0)

    def state_at(self, it):
        pg = dict(self.game.start_disk_peg)
        if it <= 0:
            return pg
        if it > self.total_iter:
            it = self.total_iter
        for d, src, dst in self.game.best_path[:it]:
            pg[d] = dst
        return pg

    def draw(self, pg):
        self.canvas.delete("all")
        base = 350
        for peg in range(1, PEGS + 1):
            x = 120 + (peg - 1) * 100
            self.canvas.create_line(x, base, x, base - 220, width=3)
            self.canvas.create_text(x, base + 24, text=str(peg), font=("Arial", 12, "bold"))
            stack = [d for d in pg if pg[d] == peg]
            stack.sort()
            y = base - 10
            for d in stack:
                diameter = peg * 10 + d
                half = max(14, diameter * 0.5)
                color = "#%06x" % random.randint(0x555555, 0xdddddd)
                self.canvas.create_rectangle(x - half, y - 8, x + half, y, fill=color, outline="black")
                self.canvas.create_text(x, y - 4, text=str(diameter), font=("Arial", 8))
                y -= 10
        self.label.config(text="Итерация %d" % self.current)

    def show(self, it):
        self.current = max(0, min(it, self.total_iter))
        self.draw(self.state_at(self.current))

    def show_pct(self, idx):
        try:
            p = int(self.entries[idx].get())
        except ValueError:
            messagebox.showerror("Ошибка", "Введите целое число от 0 до 100")
            return
        if not 0 <= p <= 100:
            messagebox.showerror("Ошибка", "Процент от 0 до 100")
            return
        it = int(round(self.total_iter * p / 100.0))
        self.show(it)


if __name__ == "__main__":
    root = tk.Tk()
    app = HanoiApp(root)
    root.mainloop()