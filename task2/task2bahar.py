
import tkinter as tk
from tkinter import messagebox
import csv

SIZE = 8
CELL = 42

w = [0] * 64
b = 0
trained = False

grid_state = [[-1 for _ in range(SIZE)] for _ in range(SIZE)]
rects = [[None for _ in range(SIZE)] for _ in range(SIZE)]

def bg_gradient(canvas, width, height):
    top = (226, 245, 232)
    bottom = (35, 105, 72)

    for i in range(height):
        ratio = i / height

        r = int(top[0] + (bottom[0] - top[0]) * ratio)
        g = int(top[1] + (bottom[1] - top[1]) * ratio)
        bl = int(top[2] + (bottom[2] - top[2]) * ratio)

        color = f"#{r:02x}{g:02x}{bl:02x}"
        canvas.create_line(0, i, width, i, fill=color)

def build_dataset():
    samples = []

    with open("hebb_x_o_dataset_400.csv", "r", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        for row in reader:
            vec = [int(row[f"p{i}"]) for i in range(1, 65)]
            target = int(row["label"])
            samples.append((vec, target))

    return samples

def train_network():
    global w, b, trained

    try:
        dataset = build_dataset()

    except FileNotFoundError:
        messagebox.showerror(
            "Error",
            "Dataset file not found"
        )
        return

    w = [0] * 64
    b = 0

    for vec, target in dataset:
        for i in range(64):
            w[i] += vec[i] * target

        b += target

    trained = True

    lbl_status.config(
        text=f"Training completed: {len(dataset)} patterns",
        fg="#d1fae5"
    )

    messagebox.showinfo(
        "Training",
        f"Hebb training completed!\nTotal patterns: {len(dataset)}"
    )

def make_x_sample():
    g = [[-1 for _ in range(SIZE)] for _ in range(SIZE)]

    for i in range(SIZE):
        g[i][i] = 1
        g[i][SIZE - 1 - i] = 1

    return [val for row in g for val in row]

def make_o_sample():
    g = [[-1 for _ in range(SIZE)] for _ in range(SIZE)]

    for r in range(1, 7):
        for c in range(1, 7):
            if r == 1 or r == 6 or c == 1 or c == 6:
                g[r][c] = 1

    return [val for row in g for val in row]

def refresh_board():
    for r in range(SIZE):
        for c in range(SIZE):
            if grid_state[r][c] == 1:
                color = "#86efac"
            else:
                color = "#174b35"

            board.itemconfig(rects[r][c], fill=color)

def on_cell_click(event):
    c = event.x // CELL
    r = event.y // CELL

    if 0 <= r < SIZE and 0 <= c < SIZE:
        if grid_state[r][c] == -1:
            grid_state[r][c] = 1
        else:
            grid_state[r][c] = -1

        refresh_board()

def clear_board():
    global grid_state

    grid_state = [[-1 for _ in range(SIZE)] for _ in range(SIZE)]

    refresh_board()

    lbl_pred.config(text="Prediction: -", fg="#ffffff")
    lbl_net.config(text="net = -")


# Load a sample pattern
def load_preset(kind):
    global grid_state

    if kind == "X":
        vec = make_x_sample()
    else:
        vec = make_o_sample()

    grid_state = [
        vec[i * SIZE:(i + 1) * SIZE]
        for i in range(SIZE)
    ]

    refresh_board()

    lbl_pred.config(text="Prediction: -", fg="#ffffff")
    lbl_net.config(text="net = -")

def predict_pattern():

    if not trained:
        messagebox.showwarning(
            "Warning",
            "Please train the network first."
        )
        return

    if all(val == -1 for row in grid_state for val in row):
        messagebox.showwarning(
            "Empty Grid",
            "Draw a pattern first."
        )
        return

    flat = [val for row in grid_state for val in row]

    net = b

    for i in range(64):
        net += w[i] * flat[i]

    if net >= 0:
        label = "Pattern: X (+1)"
        color = "#86efac"
    else:
        label = "Pattern: O (-1)"
        color = "#fcd34d"

    lbl_pred.config(text=label, fg=color)
    lbl_net.config(text=f"net = {net}")

root = tk.Tk()
root.title("Hebb X & O Recognition")
root.geometry("780x490")
root.resizable(False, False)

bg = tk.Canvas(root, width=780, height=490, highlightthickness=0)
bg.place(x=0, y=0)

bg_gradient(bg, 780, 490)


left_card = tk.Frame(
    root,
    bg="#f0fdf4",
    padx=14,
    pady=14,
    highlightbackground="#bbf7d0",
    highlightthickness=1
)
left_card.place(x=22, y=28, width=370, height=430)

tk.Label(
    left_card,
    text="X & O",
    bg="#f0fdf4",
    fg="#166534",
    font=("Segoe UI", 12, "bold")
).pack(pady=(0, 10))


board = tk.Canvas(
    left_card,
    width=SIZE * CELL,
    height=SIZE * CELL,
    bg="#174b35",
    highlightthickness=1,
    highlightbackground="#86efac"
)
board.pack()

for r in range(SIZE):
    for c in range(SIZE):
        x1 = c * CELL
        y1 = r * CELL
        x2 = x1 + CELL
        y2 = y1 + CELL

        rects[r][c] = board.create_rectangle(
            x1, y1, x2, y2,
            fill="#174b35",
            outline="#4b8064"
        )

board.bind("<Button-1>", on_cell_click)

preset_bar = tk.Frame(left_card, bg="#f0fdf4")
preset_bar.pack(pady=12, fill="x")

tk.Button(
    preset_bar,
    text="Sample X",
    command=lambda: load_preset("X"),
    bg="#15803d",
    fg="white",
    relief="flat",
    padx=10,
    pady=6
).pack(side="left", expand=True, fill="x", padx=(0, 5))

tk.Button(
    preset_bar,
    text="Sample O",
    command=lambda: load_preset("O"),
    bg="#0f766e",
    fg="white",
    relief="flat",
    padx=10,
    pady=6
).pack(side="left", expand=True, fill="x", padx=(5, 0))


right_card = tk.Frame(
    root,
    bg="#C5DDCB",
    padx=18,
    pady=18,
    highlightbackground="#86efac",
    highlightthickness=1
)
right_card.place(x=412, y=28, width=345, height=430)


tk.Label(
    right_card,
    text="Hebb X / O Detector",
    bg="#145c40",
    fg="#bbf7d0",
    font=("Segoe UI", 15, "bold")
).pack(pady=(8, 5))


tk.Button(
    right_card,
    text="Train",
    command=train_network,
    bg="#75DDA5",
    fg="#14532d",
    font=("Segoe UI", 10, "bold"),
    relief="flat",
    pady=8,
    cursor="hand2"
).pack(fill="x")


lbl_status = tk.Label(
    right_card,
    text="Not trained yet",
    bg="#104832",
    fg="#d1fae5",
    font=("Segoe UI", 9),
    pady=9
)
lbl_status.pack(fill="x", pady=(10, 25))

tk.Button(
    right_card,
    text="Recognize Pattern",
    command=predict_pattern,
    bg="#35C99A",
    fg="#064e3b",
    font=("Segoe UI", 10, "bold"),
    relief="flat",
    pady=8,
    cursor="hand2"
).pack(fill="x")

lbl_pred = tk.Label(
    right_card,
    text="Prediction: -",
    bg="#287653",
    fg="white",
    font=("Segoe UI", 12, "bold"),
    pady=18
)
lbl_pred.pack()

lbl_net = tk.Label(
    right_card,
    text="net = -",
    bg="#145c40",
    fg="#d1fae5",
    font=("Consolas", 10)
)
lbl_net.pack(pady=(0, 20))

tk.Button(
    right_card,
    text="Clear Grid",
    command=clear_board,
    bg="#DDF5E5",
    fg="#166534",
    font=("Segoe UI", 9),
    relief="flat",
    pady=6,
    cursor="hand2"
).pack(side="bottom", fill="x")


root.mainloop()
