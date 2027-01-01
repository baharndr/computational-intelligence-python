seed = 405
PI = 3.141592653589793


def my_rand():
    global seed
    seed = (seed * 1664525 + 1013904223) % 4294967296
    return seed / 4294967296


def rand_range(a, b):
    return a + int(my_rand() * (b - a + 1))


def my_cos(x):
    while x > PI:
        x -= 2 * PI
    while x < -PI:
        x += 2 * PI

    result = 1.0
    term = 1.0

    for k in range(1, 10):
        term = term * (-x * x) / ((2 * k - 1) * (2 * k))
        result += term

    return result


def calc_f(x):
    return 100 - ((x - 160) ** 2) / 400 + 20 * my_cos(2 * PI * (x - 160) / 40)


def bits_to_int(bits):
    number = 0
    for bit in bits:
        number = number * 2 + bit
    return number


def make_chromosome():
    chromosome = []
    for i in range(8):
        chromosome.append(rand_range(0, 1))
    return chromosome


def select_parent(population, fitness):
    best_index = rand_range(0, len(population) - 1)

    for i in range(2):
        index = rand_range(0, len(population) - 1)
        if fitness[index] > fitness[best_index]:
            best_index = index

    return population[best_index][:]


def crossover(parent1, parent2, rate):
    if my_rand() < rate:
        point1 = rand_range(1, 6)
        point2 = rand_range(point1 + 1, 7)

        child1 = parent1[:point1] + parent2[point1:point2] + parent1[point2:]
        child2 = parent2[:point1] + parent1[point1:point2] + parent2[point2:]

        return child1, child2

    return parent1[:], parent2[:]


def mutate(chromosome, rate):
    for i in range(8):
        if my_rand() < rate:
            chromosome[i] = 1 - chromosome[i]

    return chromosome


def solve_ga():
    pop_count = 36
    cross_prob = 0.85
    mut_prob = 0.08
    gen_limit = 80

    population = []
    for i in range(pop_count):
        population.append(make_chromosome())

    best_x = 0
    best_f = -999999
    best_bits = []
    no_improve = 0

    for gen in range(1, gen_limit + 1):
        fitness = []
        values = []

        for chromosome in population:
            x = bits_to_int(chromosome)
            values.append(x)
            fitness.append(calc_f(x))

        first_best = 0
        second_best = 1

        if fitness[second_best] > fitness[first_best]:
            first_best, second_best = second_best, first_best

        for i in range(2, pop_count):
            if fitness[i] > fitness[first_best]:
                second_best = first_best
                first_best = i
            elif fitness[i] > fitness[second_best]:
                second_best = i

        if fitness[first_best] > best_f:
            best_f = fitness[first_best]
            best_x = values[first_best]
            best_bits = population[first_best][:]
            no_improve = 0
        else:
            no_improve += 1

        print("Gen:", gen, "Best x:", best_x, "f(x):", round(best_f, 4))

        if no_improve >= 25:
            break

        new_population = [
            population[first_best][:],
            population[second_best][:]
        ]

        while len(new_population) < pop_count:
            parent1 = select_parent(population, fitness)
            parent2 = select_parent(population, fitness)

            child1, child2 = crossover(parent1, parent2, cross_prob)
            child1 = mutate(child1, mut_prob)
            child2 = mutate(child2, mut_prob)

            new_population.append(child1)
            if len(new_population) < pop_count:
                new_population.append(child2)

        population = new_population

    return best_x, best_bits, best_f


ans_x, ans_bits, ans_f = solve_ga()

print("Best x:", ans_x)
print("Binary:", ans_bits)
print("Maximum f(x):", round(ans_f, 4))