import csv
import tkinter as tk
from tkinter import messagebox

grid_size = 8
cell_px = 42
input_size = 64
hidden_size = 10
output_size = 2

alpha = 0.03
max_epochs = 200
patience = 20

seed = 42
w1 = [] 
b1 = []  
w2 = []  
b2 = []  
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


def rand_float():
    global seed
    seed = (seed * 1103515245 + 12345) % 2147483648
    return seed / 2147483648


def rand_weight(limit=0.3):
    return (rand_float() * 2.0 - 1.0) * limit


def shuffle_list(items):
    for i in range(len(items) - 1, 0, -1):
        j = int(rand_float() * (i + 1))
        items[i], items[j] = items[j], items[i]


def read_data():
    data = []
    with open("hebb_x_o_dataset_400.csv", "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            x = []
            for i in range(1, 65):
                x.append(int(row["p" + str(i)]))
            y = int(row["label"])
            t = [1, -1] if y == 1 else [-1, 1]
            data.append((x, t))
    return data


def split_data(data):
    xs = []
    os_list = []
    for item in data:
        if item[1] == [1, -1]:
            xs.append(item)
        else:
            os_list.append(item)

    shuffle_list(xs)
    shuffle_list(os_list)

    tr_x = int(len(xs) * 0.7)
    val_x = int(len(xs) * 0.85)
    tr_o = int(len(os_list) * 0.7)
    val_o = int(len(os_list) * 0.85)

    train_set = xs[:tr_x] + os_list[:tr_o]
    val_set = xs[tr_x:val_x] + os_list[tr_o:val_o]
    test_set = xs[val_x:] + os_list[val_o:]

    shuffle_list(train_set)
    shuffle_list(val_set)
    shuffle_list(test_set)

    return train_set, val_set, test_set


def bipolar_sigmoid(x):
    if x > 50:
        return 1.0
    if x < -50:
        return -1.0
    e = 2.718281828459045 ** (-x)
    return (2.0 / (1.0 + e)) - 1.0


def bipolar_deriv(y):
    return 0.5 * (1.0 + y) * (1.0 - y)


def forward(x):
    z = []
    for j in range(hidden_size):
        s = b1[j]
        for i in range(input_size):
            s += w1[j][i] * x[i]
        z.append(bipolar_sigmoid(s))

    y = []
    for k in range(output_size):
        s = b2[k]
        for j in range(hidden_size):
            s += w2[k][j] * z[j]
        y.append(bipolar_sigmoid(s))

    return z, y


def calc_mse(dataset):
    err_sum = 0.0
    for x, t in dataset:
        _, y = forward(x)
        for k in range(output_size):
            e = t[k] - y[k]
            err_sum += e * e
    return err_sum / (len(dataset) * output_size)


def calc_acc(dataset):
    correct = 0
    for x, t in dataset:
        _, y = forward(x)
        pred = [1 if y[k] >= 0 else -1 for k in range(output_size)]
        if pred == t:
            correct += 1
    return correct / len(dataset) * 100


def train():
    global w1, b1, w2, b2, trained, seed

    seed = 42
    data = read_data()
    train_set, val_set, test_set = split_data(data)

    w1 = [[rand_weight() for _ in range(input_size)] for _ in range(hidden_size)]
    b1 = [rand_weight() for _ in range(hidden_size)]
    w2 = [[rand_weight() for _ in range(hidden_size)] for _ in range(output_size)]
    b2 = [rand_weight() for _ in range(output_size)]

    best_val_mse = 999999.0
    best_ep = 1
    wait = 0
    best_w1 = best_b1 = best_w2 = best_b2 = None

    for ep in range(max_epochs):
        shuffle_list(train_set)

        for x, t in train_set:
            z, y = forward(x)

            delta_o = []
            for k in range(output_size):
                err = t[k] - y[k]
                delta_o.append(err * bipolar_deriv(y[k]))

            delta_h = []
            for j in range(hidden_size):
                s = 0.0
                for k in range(output_size):
                    s += delta_o[k] * w2[k][j]
                delta_h.append(s * bipolar_deriv(z[j]))

            for k in range(output_size):
                for j in range(hidden_size):
                    w2[k][j] += alpha * delta_o[k] * z[j]
                b2[k] += alpha * delta_o[k]

            for j in range(hidden_size):
                for i in range(input_size):
                    w1[j][i] += alpha * delta_h[j] * x[i]
                b1[j] += alpha * delta_h[j]

        val_mse = calc_mse(val_set)

        if val_mse < best_val_mse - 0.0001:
            best_val_mse = val_mse
            best_ep = ep + 1
            wait = 0
            best_w1 = [row[:] for row in w1]
            best_b1 = b1[:]
            best_w2 = [row[:] for row in w2]
            best_b2 = b2[:]
        else:
            wait += 1
            if wait >= patience:
                break

    w1, b1, w2, b2 = best_w1, best_b1, best_w2, best_b2
    train_acc = calc_acc(train_set)
    val_acc = calc_acc(val_set)
    test_acc = calc_acc(test_set)
    trained = True

    messagebox.showinfo(
        "Done",
        f"Best epoch: {best_ep} (stopped at {ep + 1})\n"
        f"Val MSE: {best_val_mse:.4f}\n"
        f"Train acc: {train_acc:.2f}%\n"
        f"Val acc: {val_acc:.2f}%\n"
        f"Test acc: {test_acc:.2f}%"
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
    result_label.config(text="Result: -", fg="#ffffff")
    net_label.config(text="y_X = - | y_O = -")


def predict():
    if not trained:
        messagebox.showwarning("Warning", "Train first.")
        return

    x = []
    for r in range(grid_size):
        for c in range(grid_size):
            x.append(board[r][c])

    _, y = forward(x)

    if y[0] > 0 and y[1] < 0:
        result_label.config(text="Result: X", fg="#86efac")
    elif y[0] < 0 and y[1] > 0:
        result_label.config(text="Result: O", fg="#fcd34d")
    else:
        result_label.config(text="Result: Unknown", fg="#fca5a5")

    net_label.config(text=f"y_X = {y[0]:.2f} | y_O = {y[1]:.2f}")


win = tk.Tk()
win.title("MLP X & O")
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
    text="MLP X / O",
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
    text="Test Pattern",
    command=predict,
    bg="#34d399",
    fg="#064e3b",
    font=("Segoe UI", 10, "bold"),
    height=38,
    radius=16
).pack(fill="x", pady=(22, 0))

result_label = tk.Label(
    right_panel,
    text="Result: -",
    bg="#145c40",
    fg="white",
    font=("Segoe UI", 12, "bold"),
    pady=18
)
result_label.pack(pady=(12, 0))

net_label = tk.Label(
    right_panel,
    text="y_X = - | y_O = -",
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