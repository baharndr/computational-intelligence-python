import tkinter as tk

seed = 519

def get_rand():
    global seed
    seed = (seed * 1103515245 + 12345) % 2147483648
    return seed / 2147483648

def rand_int(low, high):
    return low + int(get_rand() * (high - low + 1))

def random_queen_list():
    arr = [0, 1, 2, 3, 4, 5, 6, 7]
    for i in range(7, 0, -1):
        j = rand_int(0, i)
        arr[i], arr[j] = arr[j], arr[i]
    return arr

def get_conflicts(state):
    total = 0
    for i in range(8):
        for j in range(i + 1, 8):
            if abs(state[i] - state[j]) == abs(i - j):
                total += 1
    return total

def get_fitness(state):
    return 1.0 / (get_conflicts(state) + 1)

def roulette_pick(pop, fits):
    total_fit = sum(fits)
    target = get_rand() * total_fit
    current = 0.0
    for i in range(len(pop)):
        current += fits[i]
        if current >= target:
            return pop[i][:]
    return pop[-1][:]

def cross_parents(p1, p2, prob):
    if get_rand() < prob:
        cut = rand_int(1, 6)
        child = p1[:cut]
        for gene in p2:
            if gene not in child:
                child.append(gene)
        return child
    return p1[:]

def swap_mutate(state, prob):
    if get_rand() < prob:
        a = rand_int(0, 7)
        b = rand_int(0, 7)
        while a == b:
            b = rand_int(0, 7)
        state[a], state[b] = state[b], state[a]
    return state

def run_ga():
    pop_size = 70
    cross_prob = 0.8
    mut_prob = 0.3
    max_gens = 200
    elites = 2

    pop = [random_queen_list() for _ in range(pop_size)]
    best_state = None
    best_conf = 99
    conf_history = []

    for gen in range(1, max_gens + 1):
        confs = [get_conflicts(ind) for ind in pop]
        fits = [get_fitness(ind) for ind in pop]

        paired = sorted(zip(confs, fits, pop), key=lambda x: x[0])

        if paired[0][0] < best_conf:
            best_conf = paired[0][0]
            best_state = paired[0][2][:]

        conf_history.append(best_conf)
        print("Gen:", gen, "Best Conflicts:", best_conf, "Board:", best_state)

        if best_conf == 0:
            break

        new_pop = [paired[i][2][:] for i in range(elites)]

        while len(new_pop) < pop_size:
            p1 = roulette_pick(pop, fits)
            p2 = roulette_pick(pop, fits)
            child = cross_parents(p1, p2, cross_prob)
            child = swap_mutate(child, mut_prob)
            new_pop.append(child)

        pop = new_pop

    return best_state, best_conf, conf_history

def draw_result(board, conflicts, conf_history):
    win = tk.Tk()
    win.title("8 Queens GA")
    win.configure(bg="#f4f9f7")

    top = tk.Frame(win, bg="#006d5b", padx=16, pady=12)
    top.pack(fill="x", padx=16, pady=(16, 12))

    tk.Label(
        top,
        text="Eight Queens using Roulette Wheel",
        font=("Tahoma", 12, "bold"),
        bg="#006d5b",
        fg="#ffffff"
    ).pack(side="left")

    status = f"Conflicts: {conflicts}   |   Solved in Gen: {len(conf_history)}"
    tk.Label(
        top,
        text=status,
        font=("Tahoma", 10, "bold"),
        bg="#ffffff",
        fg="#006d5b",
        padx=10,
        pady=4
    ).pack(side="right")

    body = tk.Frame(win, bg="#f4f9f7")
    body.pack(padx=16, pady=(0, 16))

    chart_box = tk.Frame(
        body,
        bg="#ffffff",
        padx=12,
        pady=12,
        highlightbackground="#006d5b",
        highlightthickness=2
    )
    chart_box.grid(row=0, column=0, padx=(0, 16), sticky="n")

    tk.Label(
        chart_box,
        text="Conflicts Over Generations",
        font=("Tahoma", 10, "bold"),
        bg="#ffffff",
        fg="#006d5b"
    ).pack(anchor="w", pady=(0, 8))

    w, h = 420, 260
    pL, pR, pT, pB = 42, 20, 20, 35
    pw = w - pL - pR
    ph = h - pT - pB

    cv = tk.Canvas(
        chart_box,
        width=w,
        height=h,
        bg="#ffffff",
        highlightthickness=1,
        highlightbackground="#cde3dc"
    )
    cv.pack()

    max_c = max(conf_history) if max(conf_history) > 0 else 1
    for val in range(max_c + 1):
        y = h - pB - (val / max_c) * ph
        cv.create_line(pL, y, w - pR, y, fill="#e3f0ec")
        cv.create_text(pL - 8, y, text=str(val), anchor="e", fill="#12352c", font=("Arial", 9))

    cv.create_line(pL, pT, pL, h - pB, fill="#006d5b", width=2)
    cv.create_line(pL, h - pB, w - pR, h - pB, fill="#006d5b", width=2)
    cv.create_text(pL + pw / 2, h - 10, text="Generation", fill="#006d5b", font=("Arial", 9, "bold"))

    pts = []
    n = len(conf_history)
    for i in range(n):
        x = pL + (i / (n - 1 if n > 1 else 1)) * pw
        y = h - pB - (conf_history[i] / max_c) * ph
        pts.append((x, y))

    for i in range(n - 1):
        cv.create_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], fill="#006d5b", width=2.5)

    for i, (x, y) in enumerate(pts):
        cv.create_oval(x - 4, y - 4, x + 4, y + 4, fill="#00a86b", outline="#004d40")
        if n <= 20 or i == 0 or i == n - 1 or (i + 1) % 5 == 0:
            cv.create_text(x, h - pB + 12, text=str(i + 1), fill="#12352c", font=("Arial", 8))

    pos_str = ", ".join(f"(Col {c + 1}, Row {board[c] + 1})" for c in range(8))
    info_lbl = tk.Label(
        chart_box,
        text=f"Board: {board}\n{pos_str}",
        font=("Tahoma", 9),
        bg="#e8f5f0",
        fg="#12352c",
        justify="left",
        padx=8,
        pady=6,
        wraplength=390
    )

    state = {"show": False}
    def toggle():
        if state["show"]:
            info_lbl.pack_forget()
            btn.config(text="Show Queen Order")
            state["show"] = False
        else:
            info_lbl.pack(fill="x", pady=(10, 0))
            btn.config(text="Hide Queen Order")
            state["show"] = True

    btn = tk.Button(
        chart_box,
        text="Show Queen Order",
        command=toggle,
        bg="#006d5b",
        fg="#ffffff",
        activebackground="#004d40",
        activeforeground="#ffffff",
        font=("Tahoma", 9, "bold"),
        padx=14,
        pady=6,
        relief="flat",
        cursor="hand2"
    )
    btn.pack(anchor="w", pady=(12, 0))

    board_box = tk.Frame(
        body,
        bg="#ffffff",
        padx=12,
        pady=12,
        highlightbackground="#006d5b",
        highlightthickness=2
    )
    board_box.grid(row=0, column=1)

    cell = 48
    bc = tk.Canvas(
        board_box,
        width=8 * cell,
        height=8 * cell,
        highlightthickness=2,
        highlightbackground="#004d40"
    )
    bc.pack()

    for r in range(8):
        for c in range(8):
            x1 = c * cell
            y1 = r * cell
            color = "#ffffff" if (r + c) % 2 == 0 else "#006d5b"
            bc.create_rectangle(x1, y1, x1 + cell, y1 + cell, fill=color, outline="")
            if board[c] == r:
                qc = "#004d40" if (r + c) % 2 == 0 else "#ffffff"
                bc.create_text(
                    x1 + cell / 2,
                    y1 + cell / 2,
                    text="♛",
                    font=("Arial", 27, "bold"),
                    fill=qc
                )

    win.mainloop()

if __name__ == "__main__":
    ans_board, ans_conf, hist = run_ga()
    print("Final Board:", ans_board)
    print("Final Conflicts:", ans_conf)
    draw_result(ans_board, ans_conf, hist)