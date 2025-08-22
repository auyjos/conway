# life_tk.py
# Game of Life minimal en ventana (tkinter) con reglas B3/S23.

import random
import tkinter as tk

# ----- Parámetros fáciles de ajustar -----
ROWS     = 40     # filas del tablero
COLS     = 60     # columnas del tablero
CELL_PX  = 12     # tamaño de cada celda en pixeles
DELAY_MS = 80     # tiempo entre pasos (menor = más rápido)
DENSITY  = 0.20   # prob. inicial de celda viva (0..1)
# Bordes sin envolver (fuera del tablero cuenta como 0) para mantenerlo simple
# -----------------------------------------

# 0 = muerta, 1 = viva
def new_random_board(h, w, p):
    return [[1 if random.random() < p else 0 for _ in range(w)] for _ in range(h)]

def empty_board(h, w):
    return [[0 for _ in range(w)] for _ in range(h)]

def count_neighbors(board, r, c):
    """Vecindad de Moore (8 vecinos). Sin wrap; fuera = 0."""
    total = 0
    H, W = len(board), len(board[0])
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            rr, cc = r + dr, c + dc
            if 0 <= rr < H and 0 <= cc < W:
                total += board[rr][cc]
    return total

def step(board):
    """Reglas: nace=3; sobrevive=2 o 3; muere si <=1 o >=4."""
    H, W = len(board), len(board[0])
    nxt = empty_board(H, W)
    for r in range(H):
        for c in range(W):
            n = count_neighbors(board, r, c)
            if board[r][c] == 1:
                nxt[r][c] = 1 if n in (2, 3) else 0
            else:
                nxt[r][c] = 1 if n == 3 else 0
    return nxt

class LifeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Life (B3/S23) — Space=Play/Pause, Click=Toggle, r=random, c=clear, +/- velocidad")
        self.rows, self.cols = ROWS, COLS
        self.delay = DELAY_MS
        self.running = True

        self.canvas = tk.Canvas(
            root, width=self.cols * CELL_PX, height=self.rows * CELL_PX, bg="white"
        )
        self.canvas.pack()

        self.board = new_random_board(self.rows, self.cols, DENSITY)

        # Precrea los rectángulos para render rápido
        self.rects = [[None] * self.cols for _ in range(self.rows)]
        for r in range(self.rows):
            for c in range(self.cols):
                x0, y0 = c * CELL_PX, r * CELL_PX
                x1, y1 = x0 + CELL_PX, y0 + CELL_PX
                rect = self.canvas.create_rectangle(
                    x0, y0, x1, y1,
                    outline="#dddddd",
                    fill=("black" if self.board[r][c] else "white")
                )
                self.rects[r][c] = rect

        # Controles
        self.canvas.bind("<Button-1>", self.toggle_cell)   # click izquierdo
        root.bind("<space>", self.toggle_run)              # pausa/continua
        root.bind("r", self.randomize)                     # randomizar
        root.bind("c", self.clear)                         # limpiar
        root.bind("+", self.faster)                        # más rápido
        root.bind("-", self.slower)                        # más lento

        self.tick()

    def tick(self):
        if self.running:
            self.board = step(self.board)
            self.render()
        self.root.after(self.delay, self.tick)

    def render(self):
        for r in range(self.rows):
            for c in range(self.cols):
                self.canvas.itemconfig(
                    self.rects[r][c],
                    fill=("black" if self.board[r][c] else "white")
                )

    # ---- Acciones de UI ----
    def toggle_cell(self, event):
        r, c = event.y // CELL_PX, event.x // CELL_PX
        if 0 <= r < self.rows and 0 <= c < self.cols:
            self.board[r][c] = 1 - self.board[r][c]
            self.render()

    def toggle_run(self, _=None):
        self.running = not self.running

    def randomize(self, _=None):
        self.board = new_random_board(self.rows, self.cols, DENSITY)
        self.render()

    def clear(self, _=None):
        self.board = empty_board(self.rows, self.cols)
        self.render()

    def faster(self, _=None):
        self.delay = max(1, self.delay - 10)

    def slower(self, _=None):
        self.delay += 10

if __name__ == "__main__":
    root = tk.Tk()
    LifeApp(root)
    root.mainloop()
