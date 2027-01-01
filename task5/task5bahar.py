import csv
import tkinter as tk
from tkinter import messagebox

grid_size = 8
cell_px = 42
num_classes = 2
alpha = 0.1
theta = 0.2
max_epochs = 100

w = [[0.0] * 64 for _ in range(num_classes)]
b = [0.0] * num_classes
trained = False

board = [[-1] * grid_size for _ in range(grid_size)]
rects = [[None] * grid_size for _ in range(grid_size)]


def draw_bg(canvas, width, height):
    top = (226, 245, 232)
    bot = (35, 105, 72)

    for y in range(height):
        t = y / height
        r = int(top[0] + (bot[0] - top[0]) * t)
        g = int(top[1] + (bot[1] - top[1]) * t)
        bl = int(top[2] + (bot[2] - top[2]) * t)
        canvas.create_line(0, y, width, y, fill=f"#{r:02x}{g:02x}{bl:02x}")


def rounded_button(parent, text, command, bg, fg, font, height=38, radius=14):
    btn = tk.Canvas(
        parent,
        height=height,
        bg=parent.cget("bg"),
        highlightthickness=0,
        bd=0,
        cursor="hand2"
    )

    def draw(event=None):
        btn.delete("all")
        width = btn.winfo_width()
        h = btn.winfo_height()
        if width < 2 or h < 2:
            return

        x2 = width - 1
        y2 = h - 1
        r = min(radius, x2 // 2, y2 // 2)
        d = 2 * r

        btn.create_oval(0, 0, d, d, fill=bg, outline=bg)
        btn.create_oval(x2 - d, 0, x2, d, fill=bg, outline=bg)
        btn.create_oval(0, y2 - d, d, y2, fill=bg, outline=bg)
        btn.create_oval(x2 - d, y2 - d, x2, y2, fill=bg, outline=bg)
        btn.create_rectangle(r, 0, x2 - r, y2, fill=bg, outline=bg)
        btn.create_rectangle(0, r, x2, y2 - r, fill=bg, outline=bg)
        btn.create_text(width / 2, h / 2, text=text, fill=fg, font=font)

    btn.bind("<Configure>", draw)
    btn.bind("<Button-1>", lambda e: command())
    return btn


def read_data():
    data = []

    with open("hebb_x_o_dataset_400.csv", "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)

        for row in reader:
            x = []

            for i in range(1, 65):
                x.append(int(row["p" + str(i)]))

            y = int(row["label"])

            if y == 1:
                t = [1, -1]
            else:
                t = [-1, 1]

            data.append((x, t))

    return data


def calc_net(x, j):
    net = b[j]

    for i in range(64):
        net += w[j][i] * x[i]

    return net


def activate(net):
    if net > theta:
        return 1
    elif net < -theta:
        return -1
    return 0


def train():
    global w, b, trained

    try:
        data = read_data()
    except FileNotFoundError:
        messagebox.showerror("File Error", "not found")
        return

    w = [[0.0] * 64 for _ in range(num_classes)]
    b = [0.0] * num_classes

    for ep in range(max_epochs):
        errors = 0

        for x, t in data:
            has_err = False

            for j in range(num_classes):
                net = calc_net(x, j)
                pred = activate(net)

                if pred != t[j]:
                    has_err = True

                    for i in range(64):
                        w[j][i] += alpha * t[j] * x[i]

                    b[j] += alpha * t[j]

            if has_err:
                errors += 1

        if errors == 0:
            break

    correct = 0

    for x, t in data:
        preds = []

        for j in range(num_classes):
            preds.append(activate(calc_net(x, j)))

        if preds == t:
            correct += 1

    accuracy = correct / len(data) * 100
    trained = True

    messagebox.showinfo(
        "Training Result",
        f"Training finished in {ep + 1} epoch(s).\n"
        f"Accuracy: {accuracy:.2f}%"
    )


def update_board():
    for r in range(grid_size):
        for c in range(grid_size):
            color = "#86efac" if board[r][c] == 1 else "#174b35"
            grid_canvas.itemconfig(rects[r][c], fill=color)


def on_click(event):
    c = event.x // cell_px
    r = event.y // cell_px
    if 0 <= r < grid_size and 0 <= c < grid_size:
        board[r][c] = -board[r][c]
        update_board()


def clear_board():
    for r in range(grid_size):
        for c in range(grid_size):
            board[r][c] = -1
    update_board()
    result_label.config(text="Prediction: -", fg="#ffffff")
    net_label.config(text="net_X = - | net_O = -")


def predict():
    if not trained:
        messagebox.showwarning("Warning", "Train the perceptron first.")
        return

    x = []
    has_pixel = False
    for r in range(grid_size):
        for c in range(grid_size):
            x.append(board[r][c])
            if board[r][c] == 1:
                has_pixel = True

    if not has_pixel:
        messagebox.showwarning("Empty Grid", "Draw X or O on the grid first.")
        return

    net_x = calc_net(x, 0)
    net_o = calc_net(x, 1)
    out_x = activate(net_x)
    out_o = activate(net_o)

    if out_x == 1 and out_o == -1:
        result_label.config(text="Prediction: X (+1, -1)", fg="#86efac")
    elif out_x == -1 and out_o == 1:
        result_label.config(text="Prediction: O (-1, +1)", fg="#fcd34d")
    else:
        result_label.config(text=f"Prediction: Unknown ({out_x}, {out_o})", fg="#fca5a5")

    net_label.config(text=f"net_X = {net_x:.2f} | net_O = {net_o:.2f}")


win = tk.Tk()
win.title("Perceptron X & O - Multi-Category")
win.geometry("780x490")
win.resizable(False, False)

bg_canvas = tk.Canvas(win, width=780, height=490, highlightthickness=0)
bg_canvas.place(x=0, y=0)
draw_bg(bg_canvas, 780, 490)

left_panel = tk.Frame(
    win,
    bg="#f0fdf4",
    padx=14,
    pady=14,
    highlightbackground="#bbf7d0",
    highlightthickness=1
)
left_panel.place(x=22, y=28, width=370, height=430)

grid_canvas = tk.Canvas(
    left_panel,
    width=grid_size * cell_px,
    height=grid_size * cell_px,
    bg="#174b35",
    highlightthickness=1,
    highlightbackground="#86efac"
)
grid_canvas.pack(expand=True)

for r in range(grid_size):
    for c in range(grid_size):
        x1 = c * cell_px
        y1 = r * cell_px
        rects[r][c] = grid_canvas.create_rectangle(
            x1, y1, x1 + cell_px, y1 + cell_px,
            fill="#174b35",
            outline="#4b8064"
        )

grid_canvas.bind("<Button-1>", on_click)

right_panel = tk.Frame(
    win,
    bg="#145c40",
    padx=18,
    pady=18,
    highlightbackground="#86efac",
    highlightthickness=1
)
right_panel.place(x=412, y=28, width=345, height=430)

tk.Label(
    right_panel,
    text="Multi-Category X / O",
    bg="#145c40",
    fg="#bbf7d0",
    font=("Segoe UI", 15, "bold")
).pack(pady=(8, 22))

rounded_button(
    right_panel,
    text="Train",
    command=train,
    bg="#86efac",
    fg="#14532d",
    font=("Segoe UI", 10, "bold"),
    height=38,
    radius=16
).pack(fill="x")

rounded_button(
    right_panel,
    text="Recognize Pattern",
    command=predict,
    bg="#34d399",
    fg="#064e3b",
    font=("Segoe UI", 10, "bold"),
    height=38,
    radius=16
).pack(fill="x", pady=(22, 0))

result_label = tk.Label(
    right_panel,
    text="Prediction: -",
    bg="#145c40",
    fg="white",
    font=("Segoe UI", 12, "bold"),
    pady=18
)
result_label.pack(pady=(12, 0))

net_label = tk.Label(
    right_panel,
    text="net_X = - | net_O = -",
    bg="#145c40",
    fg="#d1fae5",
    font=("Consolas", 10)
)
net_label.pack(pady=(0, 20))

rounded_button(
    right_panel,
    text="Clear",
    command=clear_board,
    bg="#dcfce7",
    fg="#166534",
    font=("Segoe UI", 9),
    height=34,
    radius=14
).pack(side="bottom", fill="x")

win.mainloop()