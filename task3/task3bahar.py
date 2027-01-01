import tkinter as tk
from tkinter import messagebox

ALPHA = 1
THETA = 0.2

default_data = [
    (0, 0, -1),
    (0, 1, -1),
    (1, 0, -1),
    (1, 1, 1)
]

samples = default_data.copy()
w1, w2, b = 0, 0, 0
is_trained = False
last_epoch = 0

def activate(net):
    if net >= THETA:
        return 1
    return -1

def run_training():
    global w1, w2, b, is_trained, last_epoch

    w1 = 0
    w2 = 0
    b = 0
    is_trained = False

    max_epochs = 200

    for epoch in range(max_epochs):
        error = 0

        for x1, x2, target in samples:
            net = w1 * x1 + w2 * x2 + b
            output = activate(net)

            if output != target:
                w1 += ALPHA * target * x1
                w2 += ALPHA * target * x2
                b += ALPHA * target
                error += 1

        last_epoch = epoch + 1

        if error == 0:
            is_trained = True
            break

    if is_trained:
        messagebox.showinfo("Training", "Training completed")
    else:
        messagebox.showwarning("Training", "Training was not completed")

    lbl_weights.config(
        text=f"w1 = {w1:g}, w2 = {w2:g}, b = {b:g}"
    )

def add_row():
    global is_trained

    try:
        x1 = int(in_x1.get())
        x2 = int(in_x2.get())
        y = int(in_y.get())

    except ValueError:
        messagebox.showerror("Error", "invalid")
        return

    if x1 not in (0, 1) or x2 not in (0, 1):
        messagebox.showwarning("Warning", "inputs must be 0 or 1.")
        return

    if y not in (-1, 1):
        messagebox.showwarning("Warning", "inputs must be +1 or -1.")
        return

    samples.append((x1, x2, y))
    is_trained = False

    lbl_count.config(text=f"Dataset rows: {len(samples)}")

    lbl_out.config(text="Output: -")
    
    for entry in (in_x1, in_x2, in_y):
        entry.delete(0, tk.END)

def test_input():
    if not is_trained:
        messagebox.showwarning(
            "Warning",
            "Please train at first."
        )
        return

    try:
        x1 = int(in_tx1.get())
        x2 = int(in_tx2.get())

    except ValueError:
        messagebox.showerror("Error", "invalid inputs")
        return

    if x1 not in (0, 1) or x2 not in (0, 1):
        messagebox.showwarning("Warning", "Inputs must be 0 or 1")
        return

    net = w1 * x1 + w2 * x2 + b
    output = activate(net)

    lbl_out.config(
        text=f"Output: {output}   (net = {net:g})"
    )

def reset_default():
    global samples, w1, w2, b, is_trained, last_epoch

    samples = default_data.copy()

    w1 = 0
    w2 = 0
    b = 0
    is_trained = False
    last_epoch = 0

    lbl_count.config(text="Dataset rows: 4")
    lbl_weights.config(text="w1 = 0, w2 = 0, b = 0")
    lbl_out.config(text="Output: -")

    for entry in (in_x1, in_x2, in_y, in_tx1, in_tx2):
        entry.delete(0, tk.END)

root = tk.Tk()
root.title("Perceptron AND")
root.geometry("430x500")
root.configure(bg="#edf5f0")
root.resizable(False, False)

card = tk.Frame(
    root,
    bg="#ffffff",
    padx=20,
    pady=18,
    highlightbackground="#b7d4c0",
    highlightthickness=1
)
card.pack(fill="both", expand=True, padx=18, pady=18)


tk.Label(
    card,
    text="Perceptron AND",
    bg="#ffffff",
    fg="#14532d",
    font=("Segoe UI", 15, "bold")
).pack()

tk.Label(
    card,
    text="x (0, 1) | y (-1, +1)",
    bg="#ffffff",
    fg="#4b6353",
    font=("Segoe UI", 9)
).pack(pady=(2, 12))




add_frame = tk.Frame(
    card,
    bg="#f4f9f5",
    padx=12,
    pady=10
)
add_frame.pack(fill="x")

tk.Label(
    add_frame,
    text="Add Training Row:",
    bg="#f4f9f5",
    fg="#1e293b"
).grid(row=0, column=0, columnspan=6, sticky="w", pady=6)


tk.Label(add_frame, text="x1:", bg="#f4f9f5", fg="#1e293b").grid(row=1, column=0)
in_x1 = tk.Entry(add_frame, width=4, justify="center")
in_x1.grid(row=1, column=1, padx=4)

tk.Label(add_frame, text="x2:", bg="#f4f9f5", fg="#1e293b").grid(row=1, column=2)
in_x2 = tk.Entry(add_frame, width=4, justify="center")
in_x2.grid(row=1, column=3, padx=4)

tk.Label(add_frame, text="y:", bg="#f4f9f5", fg="#1e293b").grid(row=1, column=4)
in_y = tk.Entry(add_frame, width=4, justify="center")
in_y.grid(row=1, column=5, padx=4)


tk.Button(
    add_frame,
    text="Add",
    command=add_row,
    bg="#15803d",
    fg="white",
    relief="flat",
    padx=10
).grid(row=1, column=6, padx=4)


lbl_count = tk.Label(
    card,
    text="Dataset rows: 4",
    bg="#ffffff",
    fg="#334155"
)
lbl_count.pack(anchor="w", pady=8)

tk.Button(
    card,
    text="Train",
    command=run_training,
    bg="#166534",
    fg="white",
    relief="flat",
    pady=7
).pack(fill="x")


lbl_weights = tk.Label(
    card,
    text="w1 = 0   ,   w2 = 0   ,   b = 0",
    bg="#f0fdf4",
    fg="#15803d",
    font=("Consolas", 10, "bold"),
    pady=8
)
lbl_weights.pack(fill="x", pady=8)




tk.Frame(
    card,
    height=1,
    bg="#cbd5e1"
).pack(fill="x", pady=14)


tk.Label(
    card,
    text="Test",
    bg="#ffffff",
    fg="#14532d",
    font=("Segoe UI", 10, "bold")
).pack(anchor="w")


test_row = tk.Frame(card, bg="#ffffff")
test_row.pack(pady=8, fill="x")


tk.Label(test_row, text="x1:", bg="#ffffff", fg="#1e293b").pack(side="left")

in_tx1 = tk.Entry(test_row, width=6, justify="center")
in_tx1.pack(side="left", padx=(4, 14))


tk.Label(test_row, text="x2:", bg="#ffffff", fg="#1e293b").pack(side="left")

in_tx2 = tk.Entry(test_row, width=6, justify="center")
in_tx2.pack(side="left", padx=(4, 14))


tk.Button(
    test_row,
    text="Test",
    command=test_input,
    bg="#16a34a",
    fg="white",
    relief="flat",
    padx=14,
    pady=4
).pack(side="right")


lbl_out = tk.Label(
    card,
    text="Output: -",
    bg="#ffffff",
    fg="#15803d",
    font=("Consolas", 11, "bold"),
    pady=8
)
lbl_out.pack()

tk.Button(
    card,
    text="Reset to defalt",
    command=reset_default,
    bg="#e2e8f0",
    fg="#1e293b",
    relief="flat",
    pady=5
).pack(side="bottom", fill="x")


root.mainloop()