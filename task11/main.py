
import math
import random
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs


def read_cities():
    cities = []

    with open("TSP51.txt", "r") as file:
        lines = file.readlines()

    for line in lines:
        parts = line.strip().split()

        if len(parts) == 3:
            city_id = int(parts[0])
            x = float(parts[1])
            y = float(parts[2])
            cities.append([city_id, x, y])

    return cities


cities_list = read_cities()


def distance(c1, c2):
    dx = c1[1] - c2[1]
    dy = c1[2] - c2[2]
    return math.sqrt(dx * dx + dy * dy)


def path_distance(path):
    total = 0

    for i in range(len(path) - 1):
        c1 = cities_list[path[i] - 1]
        c2 = cities_list[path[i + 1] - 1]
        total += distance(c1, c2)

    first = cities_list[path[0] - 1]
    last = cities_list[path[-1] - 1]
    total += distance(last, first)

    return total


def create_population(pop_size, city_count):
    population = []

    for i in range(pop_size):
        chrom = list(range(1, city_count + 1))
        random.shuffle(chrom)
        population.append(chrom)

    return population


def tournament_selection(population):
    k = 5
    best = None
    best_cost = 9999999

    for i in range(k):
        r = random.randint(0, len(population) - 1)
        candidate = population[r]
        cost = path_distance(candidate)

        if cost < best_cost:
            best_cost = cost
            best = candidate

    return best[:]


def ox_crossover(p1, p2):
    n = len(p1)

    cut1 = random.randint(0, n - 1)
    cut2 = random.randint(0, n - 1)

    if cut1 > cut2:
        temp = cut1
        cut1 = cut2
        cut2 = temp

    child = [0] * n

    for i in range(cut1, cut2 + 1):
        child[i] = p1[i]

    pos = (cut2 + 1) % n

    for i in range(n):
        gene = p2[(cut2 + 1 + i) % n]

        if gene not in child:
            child[pos] = gene
            pos = (pos + 1) % n

    return child


def swap_mutation(path):
    new_path = path[:]

    if len(new_path) < 2:
        return new_path

    i = random.randint(0, len(new_path) - 1)
    j = random.randint(0, len(new_path) - 1)

    temp = new_path[i]
    new_path[i] = new_path[j]
    new_path[j] = temp

    return new_path


def run_ga(pop_size, generations, pc, pm):
    population = create_population(pop_size, len(cities_list))

    best_path = None
    best_dist = 9999999
    history = []
    no_change = 0

    for gen in range(generations):

        population.sort(key=path_distance)
        current_best = path_distance(population[0])

        if current_best < best_dist:
            best_dist = current_best
            best_path = population[0][:]
            no_change = 0
        else:
            no_change += 1

        history.append(round(best_dist, 2))

        if no_change >= 100:
            break

        next_gen = []

        for i in range(min(10, pop_size)):
            next_gen.append(population[i][:])

        while len(next_gen) < pop_size:

            parent1 = tournament_selection(population)
            parent2 = tournament_selection(population)

            if random.random() < pc:
                child = ox_crossover(parent1, parent2)
            else:
                child = parent1[:]

            if random.random() < pm:
                child = swap_mutation(child)

            next_gen.append(child)

        population = next_gen

    return best_path, round(best_dist, 2), history


def draw_map(cities, route):
    w = 560
    h = 430
    pad = 35

    max_x = 0
    max_y = 0

    for c in cities:
        if c[1] > max_x:
            max_x = c[1]

        if c[2] > max_y:
            max_y = c[2]

    points = ""

    for cid in route:
        c = cities[cid - 1]
        x = pad + (c[1] / max_x) * (w - 2 * pad)
        y = h - pad - (c[2] / max_y) * (h - 2 * pad)
        points += f"{x},{y} "

    svg = f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">'
    svg += f'<polygon points="{points}" fill="none" stroke="#6d35bd" stroke-width="2" />'

    for c in cities:
        x = pad + (c[1] / max_x) * (w - 2 * pad)
        y = h - pad - (c[2] / max_y) * (h - 2 * pad)

        if c[0] == route[0]:
            color = "#ec4899"
            r = 6
        else:
            color = "#4c1d95"
            r = 4

        svg += f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" />'
        svg += f'<text x="{x + 5}" y="{y - 5}" font-size="10" fill="#2e1065">{c[0]}</text>'

    svg += '</svg>'

    return svg


def draw_chart(history):
    w = 560
    h = 430
    pad = 50

    max_v = max(history)
    min_v = min(history)

    diff = max_v - min_v

    if diff == 0:
        diff = 1

    points = ""
    n = len(history)

    for i in range(n):
        if n == 1:
            x = w / 2
        else:
            x = pad + (i / (n - 1)) * (w - 2 * pad)

        y = h - pad - ((history[i] - min_v) / diff) * (h - 2 * pad)
        points += f"{x},{y} "

    svg = f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">'
    svg += f'<line x1="{pad}" y1="{pad}" x2="{pad}" y2="{h - pad}" stroke="#aaa" />'
    svg += f'<line x1="{pad}" y1="{h - pad}" x2="{w - pad}" y2="{h - pad}" stroke="#aaa" />'
    svg += f'<polyline points="{points}" fill="none" stroke="#6d28d9" stroke-width="2.2" />'
    svg += f'<text x="10" y="{pad}" font-size="11" fill="#4c1d95">{int(max_v)}</text>'
    svg += f'<text x="10" y="{h - pad}" font-size="11" fill="#4c1d95">{int(min_v)}</text>'
    svg += f'<text x="{pad}" y="{h - 25}" font-size="11" fill="#4c1d95">1</text>'
    svg += f'<text x="{w - pad - 15}" y="{h - 25}" font-size="11" fill="#4c1d95">{n}</text>'
    svg += '</svg>'

    return svg


class MyHandler(BaseHTTPRequestHandler):

    def do_GET(self):

        if self.path == "/style.css":
            with open("style.css", "rb") as file:
                data = file.read()

            self.send_response(200)
            self.send_header("Content-Type", "text/css; charset=utf-8")
            self.end_headers()
            self.wfile.write(data)
            return

        if urlparse(self.path).path == "/":

            pop = 300
            gen = 300
            pc = 0.85
            pm = 0.16

            params = parse_qs(urlparse(self.path).query)

            try:
                pop = int(params.get("pop", [pop])[0])
                gen = int(params.get("gen", [gen])[0])
                pc = float(params.get("pc", [pc])[0])
                pm = float(params.get("pm", [pm])[0])

            except ValueError:
                self.send_error(400, "invalid value")
                return

            if not (50 <= pop <= 1000 and 50 <= gen <= 3000):
                self.send_error(400, "invalid pop size")
                return

            if not (0.1 <= pc <= 1 and 0.01 <= pm <= 1):
                self.send_error(400, "invalid")
                return

            route, best_d, hist = run_ga(pop, gen, pc, pm)

            with open("index.html", "r", encoding="utf-8") as file:
                html = file.read()

            route_text = ""

            for city_id in route:
                route_text += str(city_id) + " -> "

            route_text += str(route[0])

            html = html.replace("{{BEST_DISTANCE}}", str(best_d))
            html = html.replace("{{GEN_COUNT}}", str(len(hist)))
            html = html.replace("{{POP}}", str(pop))
            html = html.replace("{{GEN}}", str(gen))
            html = html.replace("{{PC}}", str(pc))
            html = html.replace("{{PM}}", str(pm))
            html = html.replace("{{MAP_SVG}}", draw_map(cities_list, route))
            html = html.replace("{{CHART_SVG}}", draw_chart(hist))
            html = html.replace("{{ROUTE_TEXT}}", route_text)

            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(html.encode("utf-8"))

    def log_message(self, format, *args):
        pass


server = HTTPServer(("127.0.0.1", 8000), MyHandler)

webbrowser.open("http://127.0.0.1:8000")

server.serve_forever()
