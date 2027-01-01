import zipfile
import xml.etree.ElementTree as ET
import tkinter as tk
from tkinter import messagebox

n_in = 21
n_hidden = 10
n_out = 3
alpha = 0.08
max_epochs = 80
patience = 15

seed = 42
w1 = []
b1 = []
w2 = []
b2 = []
means = []
stds = []
trained = False

names = ["Normal", "Hyperfunction", "Subnormal"]


def my_rand():
    global seed
    seed = (seed * 1103515245 + 12345) % 2147483648
    return seed / 2147483648


def rand_w():
    return (my_rand() * 2 - 1) * 0.3


def shuffle_list(arr):
    for i in range(len(arr) - 1, 0, -1):
        j = int(my_rand() * (i + 1))
        arr[i], arr[j] = arr[j], arr[i]


def sigmoid(x):
    if x > 50:
        return 1.0
    if x < -50:
        return 0.0
    return 1 / (1 + 2.718281828459045 ** (-x))


def col_idx(cell_ref):
    n = 0
    for ch in cell_ref:
        if "A" <= ch <= "Z":
            n = n * 26 + ord(ch) - 64
        else:
            break
    return n - 1


def read_xlsx(path):
    ns = {"a": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    rows = []
    for row in root.findall(".//a:sheetData/a:row", ns):
        vals = {}
        for c in row.findall("a:c", ns):
            v = c.find("a:v", ns)
            vals[col_idx(c.attrib["r"])] = float(v.text) if v is not None else 0.0
        max_c = max(vals) + 1
        rows.append([vals.get(i, 0.0) for i in range(max_c)])
    return rows


def read_data():
    x_rows = read_xlsx("thyroidInputs.xlsx")
    t_rows = read_xlsx("thyroidTargets.xlsx")
    data = []
    for j in range(len(x_rows[0])):
        x = [x_rows[i][j] for i in range(len(x_rows))]
        t = [int(t_rows[k][j]) for k in range(len(t_rows))]
        data.append((x, t))
    return data


def split_data(data):
    groups = [[], [], []]
    for item in data:
        groups[item[1].index(1)].append(item)

    tr, va, te = [], [], []
    for g in groups:
        shuffle_list(g)
        c1 = int(len(g) * 0.7)
        c2 = int(len(g) * 0.85)
        tr += g[:c1]
        va += g[c1:c2]
        te += g[c2:]

    shuffle_list(tr)
    shuffle_list(va)
    shuffle_list(te)
    return tr, va, te


def get_norm(tr):
    n = len(tr)
    m = [0.0] * n_in
    for x, _ in tr:
        for i in range(n_in):
            m[i] += x[i]
    m = [v / n for v in m]

    s = [0.0] * n_in
    for x, _ in tr:
        for i in range(n_in):
            s[i] += (x[i] - m[i]) ** 2
    s = [(v / n) ** 0.5 for v in s]
    s = [v if v > 1e-8 else 1.0 for v in s]
    return m, s


def norm_data(ds):
    res = []
    for x, t in ds:
        nx = [(x[i] - means[i]) / stds[i] for i in range(n_in)]
        res.append((nx, t))
    return res


def forward(x):
    z = []
    for j in range(n_hidden):
        s = b1[j]
        for i in range(n_in):
            s += w1[j][i] * x[i]
        z.append(sigmoid(s))

    y = []
    for k in range(n_out):
        s = b2[k]
        for j in range(n_hidden):
            s += w2[k][j] * z[j]
        y.append(sigmoid(s))
    return z, y


def eval_data(ds):
    err_sum = 0.0
    ok = 0
    cm = [[0] * n_out for _ in range(n_out)]
    for x, t in ds:
        _, y = forward(x)
        for k in range(n_out):
            err_sum += (t[k] - y[k]) ** 2
        pred = y.index(max(y))
        real = t.index(1)
        cm[real][pred] += 1
        if pred == real:
            ok += 1
    return err_sum / (len(ds) * n_out), ok / len(ds) * 100, cm


def train():
    global w1, b1, w2, b2, means, stds, trained, seed

    status_lbl.config(text="Training...")
    win.update()

    seed = 42
    data = read_data()
    tr, va, te = split_data(data)
    means, stds = get_norm(tr)
    tr = norm_data(tr)
    va = norm_data(va)
    te = norm_data(te)

    w1 = [[rand_w() for _ in range(n_in)] for _ in range(n_hidden)]
    b1 = [rand_w() for _ in range(n_hidden)]
    w2 = [[rand_w() for _ in range(n_hidden)] for _ in range(n_out)]
    b2 = [rand_w() for _ in range(n_out)]

    best_mse = 999999.0
    best_ep = 1
    wait = 0
    best_w = None
    tr_hist = []
    va_hist = []

    for ep in range(max_epochs):
        shuffle_list(tr)
        ep_err = 0.0

        for x, t in tr:
            z, y = forward(x)

            delta_o = []
            for k in range(n_out):
                err = t[k] - y[k]
                ep_err += err * err
                delta_o.append(err * y[k] * (1 - y[k]))

            delta_h = []
            for j in range(n_hidden):
                s = 0.0
                for k in range(n_out):
                    s += delta_o[k] * w2[k][j]
                delta_h.append(s * z[j] * (1 - z[j]))

            for k in range(n_out):
                for j in range(n_hidden):
                    w2[k][j] += alpha * delta_o[k] * z[j]
                b2[k] += alpha * delta_o[k]

            for j in range(n_hidden):
                for i in range(n_in):
                    w1[j][i] += alpha * delta_h[j] * x[i]
                b1[j] += alpha * delta_h[j]

        tr_mse = ep_err / (len(tr) * n_out)
        va_mse, _, _ = eval_data(va)
        tr_hist.append(tr_mse)
        va_hist.append(va_mse)

        if va_mse < best_mse - 0.00001:
            best_mse = va_mse
            best_ep = ep + 1
            wait = 0
            best_w = ([r[:] for r in w1], b1[:], [r[:] for r in w2], b2[:])
        else:
            wait += 1
            if wait >= patience:
                break

    w1, b1, w2, b2 = best_w
    tr_mse, tr_acc, _ = eval_data(tr)
    va_mse, va_acc, _ = eval_data(va)
    te_mse, te_acc, te_cm = eval_data(te)
    trained = True

    draw_plots(tr_hist, va_hist, best_ep, te_cm)
    status_lbl.config(text=f"Best epoch: {best_ep}")
    res_lbl.config(
        text=(
            f"Train: {tr_acc:.2f}% (MSE {tr_mse:.4f})\n"
            f"Val:   {va_acc:.2f}% (MSE {va_mse:.4f})\n"
            f"Test:  {te_acc:.2f}% (MSE {te_mse:.4f})"
        )
    )


def predict_one():
    if not trained:
        messagebox.showwarning("Warning", "Train first")
        return

    parts = entry.get().strip().split(",")
    if len(parts) != n_in:
        messagebox.showwarning("Warning", "Wrong format!")
        return

    vals = [float(p) for p in parts]
    nx = [(vals[i] - means[i]) / stds[i] for i in range(n_in)]
    _, y = forward(nx)
    cls = y.index(max(y))
    pred_lbl.config(text=f"{names[cls]} ({y[0]:.2f}, {y[1]:.2f}, {y[2]:.2f})")


def draw_plots(tr_hist, va_hist, best_ep, cm):
    plot_canvas.delete("all")
    x0, y0, pw, ph = 50, 25, 380, 130
    plot_canvas.create_text(240, 12, text="MSE (green: train, orange: val)", fill="#14532d", font=("Arial", 9, "bold"))
    plot_canvas.create_line(x0, y0, x0, y0 + ph)
    plot_canvas.create_line(x0, y0 + ph, x0 + pw, y0 + ph)

    hi = max(max(tr_hist), max(va_hist))
    lo = min(min(tr_hist), min(va_hist))
    diff = hi - lo if hi != lo else 1
    n = len(tr_hist)

    plot_canvas.create_text(25, y0 + 5, text=f"{hi:.3f}", font=("Arial", 8))
    plot_canvas.create_text(25, y0 + ph, text=f"{lo:.3f}", font=("Arial", 8))

    for i in range(n - 1):
        px1 = x0 + i / max(1, n - 1) * pw
        px2 = x0 + (i + 1) / max(1, n - 1) * pw

        py1 = y0 + ph - (tr_hist[i] - lo) / diff * ph
        py2 = y0 + ph - (tr_hist[i + 1] - lo) / diff * ph
        plot_canvas.create_line(px1, py1, px2, py2, fill="#16a34a", width=2)

        vy1 = y0 + ph - (va_hist[i] - lo) / diff * ph
        vy2 = y0 + ph - (va_hist[i + 1] - lo) / diff * ph
        plot_canvas.create_line(px1, vy1, px2, vy2, fill="#ea580c", width=2)

    bx = x0 + (best_ep - 1) / max(1, n - 1) * pw
    plot_canvas.create_line(bx, y0, bx, y0 + ph, fill="red")
    plot_canvas.create_text(240, y0 + ph + 14, text=f"epochs: {n} (best: {best_ep})", font=("Arial", 8))

    cx0, cy0, cw, ch = 120, 220, 95, 48
    plot_canvas.create_text(240, 198, text="Test Confusion Matrix", fill="#14532d", font=("Arial", 9, "bold"))
    tags = ["Normal", "Hyper", "Subnormal"]
    for k in range(3):
        plot_canvas.create_text(cx0 + k * cw + cw / 2, cy0 - 10, text=tags[k], font=("Arial", 8))
        plot_canvas.create_text(cx0 - 40, cy0 + k * ch + ch / 2, text=tags[k], font=("Arial", 8))

    for r in range(3):
        for c in range(3):
            x1 = cx0 + c * cw
            y1 = cy0 + r * ch
            color = "#bbf7d0" if r == c else ("#fecaca" if cm[r][c] > 0 else "#ffffff")
            plot_canvas.create_rectangle(x1, y1, x1 + cw, y1 + ch, fill=color, outline="#4b5563")
            plot_canvas.create_text(x1 + cw / 2, y1 + ch / 2, text=str(cm[r][c]), font=("Arial", 10, "bold"))


win = tk.Tk()
win.title("MLP Thyroid")
win.geometry("760x420")
win.configure(bg="#145c40")

left = tk.Frame(win, bg="#f0fdf4", padx=6, pady=6)
left.place(x=15, y=15, width=465, height=390)

plot_canvas = tk.Canvas(left, width=450, height=375, bg="#f0fdf4", highlightthickness=0)
plot_canvas.pack()
plot_canvas.create_text(225, 185, text="Click Train to start", fill="#166534", font=("Arial", 11))

right = tk.Frame(win, bg="#145c40", padx=12, pady=12)
right.place(x=495, y=15, width=250, height=390)

tk.Label(right, text="Thyroid MLP (21-10-3)", bg="#145c40", fg="#bbf7d0", font=("Arial", 13, "bold")).pack(pady=(5, 18))
tk.Button(right, text="Train", command=train, bg="#86efac", fg="#14532d", font=("Arial", 10, "bold"), height=2).pack(fill="x")

status_lbl = tk.Label(right, text="Not trained", bg="#145c40", fg="#fde68a", font=("Arial", 10))
status_lbl.pack(pady=(14, 6))

res_lbl = tk.Label(right, text="Train: -\nVal:   -\nTest:  -", bg="#145c40", fg="white", font=("Consolas", 9), justify="left")
res_lbl.pack(pady=(4, 22))

tk.Label(right, text="Test sample", bg="#145c40", fg="#bbf7d0", font=("Arial", 8)).pack(anchor="w")
entry = tk.Entry(right, font=("Consolas", 8))
entry.pack(fill="x", pady=(4, 8))

tk.Button(right, text="Predict", command=predict_one, bg="#34d399", fg="#064e3b", font=("Arial", 10, "bold")).pack(fill="x")

pred_lbl = tk.Label(right, text="-", bg="#145c40", fg="white", font=("Arial", 9, "bold"), wraplength=220)
pred_lbl.pack(pady=(14, 0))

win.mainloop()