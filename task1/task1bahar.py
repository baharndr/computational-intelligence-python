import tkinter as tk
from tkinter import messagebox

w1 = 0
w2 = 0
b = 0

points = []

def to_pixel(x, y):
    px = (x + 2) * 90
    py = 360 - (y + 2) * 90
    return px, py


def draw():
    canvas.delete("all")

    for i in [-1.5, -1, -0.5, 0.5, 1, 1.5]:
        x, y = to_pixel(i, 0)
        canvas.create_line(x, 0, x, 360, fill="#e8f5e9")

        x, y = to_pixel(0, i)
        canvas.create_line(0, y, 360, y, fill="#e8f5e9")

    ox, oy = to_pixel(0, 0)

    canvas.create_line(0, oy, 360, oy, fill="gray", width=1.5)
    canvas.create_line(ox, 0, ox, 360, fill="gray", width=1.5)

    canvas.create_text(345, oy - 12, text="x1", fill="gray")
    canvas.create_text(ox + 12, 12, text="x2", fill="gray")

    for x1, x2, y in points:
        px, py = to_pixel(x1, x2)

        if y == 1:
            color = "green"
        else:
            color = "red"

        canvas.create_oval(
            px - 5, py - 5, px + 5, py + 5,
            fill=color, outline=color
        )

        canvas.create_text(
            px, py - 13,
            text=f"({x1},{x2})",
            fill=color
        )
    if w1 != 0 or w2 != 0:

        if w2 != 0:
            y1 = (-b + 2 * w1) / w2
            y2 = (-b - 2 * w1) / w2

            p1 = to_pixel(-2, y1)
            p2 = to_pixel(2, y2)

        else:
            x = -b / w1

            p1 = to_pixel(x, -2)
            p2 = to_pixel(x, 2)

        canvas.create_line(
            p1[0], p1[1],
            p2[0], p2[1],
            fill="#0f5132",
            width=2
        )

def train():
    global w1, w2, b

    try:
        x1 = int(ent_x1.get())
        x2 = int(ent_x2.get())
        y = int(ent_y.get())

    except ValueError:
        messagebox.showerror("Error", "Please enter valid values.")
        return

    if x1 not in [-1, 1] or x2 not in [-1, 1] or y not in [-1, 1]:
        messagebox.showwarning("Warning", "Values must be +1 or -1.")
        return

    if len(points) == 4:
        messagebox.showinfo("Info", "Training is already complete.")
        return

    for old_x1, old_x2, old_y in points:
        if old_x1 == x1 and old_x2 == x2:
            messagebox.showwarning("Warning", "This input already exists.")
            return

    w1 = w1 + x1 * y
    w2 = w2 + x2 * y
    b = b + y

    points.append((x1, x2, y))

    lbl_w.config(
        text=f"w1 = {w1}    w2 = {w2}    b = {b}"
    )

    lbl_count.config(
        text=f"Training samples: {len(points)} / 4"
    )

    ent_x1.delete(0, tk.END)
    ent_x2.delete(0, tk.END)
    ent_y.delete(0, tk.END)

    draw()

    if len(points) == 4:
        messagebox.showinfo("Done", "Training completed.")


def test():
    try:
        x1 = int(ent_tx1.get())
        x2 = int(ent_tx2.get())

    except ValueError:
        messagebox.showerror("Error", "Enter valid values.")
        return

    if x1 not in [-1, 1] or x2 not in [-1, 1]:
        messagebox.showwarning("Warning", "Values must be +1 or -1.")
        return

    net = w1 * x1 + w2 * x2 + b

    if net >= 0:
        output = 1
    else:
        output = -1

    lbl_ans.config(text=f"Output: {output}")


def reset():
    global w1, w2, b, points

    w1 = 0
    w2 = 0
    b = 0
    points = []

    lbl_w.config(text="w1 = 0    w2 = 0    b = 0")
    lbl_count.config(text="Training samples: 0 / 4")
    lbl_ans.config(text="Output: -")

    for entry in [ent_x1, ent_x2, ent_y, ent_tx1, ent_tx2]:
        entry.delete(0, tk.END)

    draw()


root = tk.Tk()
root.title("Hebb AND Deployment")
root.configure(bg="#f4f9f4")
root.resizable(False, False)


left_panel = tk.Frame(
    root, bg="white", bd=1, relief="solid",
    padx=10, pady=10
)
left_panel.grid(row=0, column=0, padx=15, pady=15)

canvas = tk.Canvas(
    left_panel,
    width=360,
    height=360,
    bg="white",
    highlightthickness=0
)
canvas.pack()


right_panel = tk.Frame(
    root, bg="white", bd=1, relief="solid",
    padx=20, pady=15
)
right_panel.grid(row=0, column=1, padx=(0, 15), pady=15)

tk.Label(
    right_panel,
    text="Hebb AND (+1 / -1)",
    bg="white",
    fg="#1b7a43",
    font=("Tahoma", 12, "bold")
).grid(row=0, column=0, columnspan=2, pady=10)


tk.Label(right_panel, text="x1:", bg="white").grid(row=1, column=0)
ent_x1 = tk.Entry(right_panel, width=14)
ent_x1.grid(row=1, column=1, pady=4)

tk.Label(right_panel, text="x2:", bg="white").grid(row=2, column=0)
ent_x2 = tk.Entry(right_panel, width=14)
ent_x2.grid(row=2, column=1, pady=4)

tk.Label(right_panel, text="y:", bg="white").grid(row=3, column=0)
ent_y = tk.Entry(right_panel, width=14)
ent_y.grid(row=3, column=1, pady=4)


tk.Button(
    right_panel,
    text="Train",
    command=train,
    bg="#1b7a43",
    fg="white",
    width=18
).grid(row=4, column=0, columnspan=2, pady=10)


lbl_count = tk.Label(
    right_panel,
    text="Training samples count: 0 / 4",
    bg="white"
)
lbl_count.grid(row=5, column=0, columnspan=2)

lbl_w = tk.Label(
    right_panel,
    text="w1 = 0    w2 = 0    b = 0",
    bg="#e8f5e9",
    fg="#0f5132",
    font=("Tahoma", 9, "bold"),
    pady=6,
    width=25
)
lbl_w.grid(row=6, column=0, columnspan=2, pady=8)


tk.Frame(
    right_panel, height=1, bg="#c8e6c9"
).grid(row=7, column=0, columnspan=2, sticky="ew", pady=10)


tk.Label(right_panel, text="Test x1:", bg="white").grid(row=8, column=0)
ent_tx1 = tk.Entry(right_panel, width=14)
ent_tx1.grid(row=8, column=1, pady=4)

tk.Label(right_panel, text="Test x2:", bg="white").grid(row=9, column=0)
ent_tx2 = tk.Entry(right_panel, width=14)
ent_tx2.grid(row=9, column=1, pady=4)


tk.Button(
    right_panel,
    text="Test",
    command=test,
    bg="#2e7d32",
    fg="white",
    width=18
).grid(row=10, column=0, columnspan=2, pady=10)


lbl_ans = tk.Label(
    right_panel,
    text="Output: -",
    bg="white",
    fg="#1b7a43",
    font=("Tahoma", 10, "bold")
)
lbl_ans.grid(row=11, column=0, columnspan=2)


tk.Button(
    right_panel,
    text="Reset",
    command=reset,
    bg="#e0e0e0",
    width=18
).grid(row=12, column=0, columnspan=2, pady=15)


draw()
root.mainloop()
