"""Случайные деревья и случайные изменения: создание, мутация, скрещивание.

Каждая функция делает одно маленькое действие и строит новое дерево, не трогая исходное.
"""

from fractions import Fraction

from core import catalog, tree

LEAF_CHANCE = 4        # на каждом уровне вероятность листа равна 1 / LEAF_CHANCE
SUBTREE_DEPTH = 3      # глубина свежего поддерева при мутации


def make_constant_pool():
    """Набор констант, из которых эволюция собирает формулы: малые целые и простые дроби.

    Вход:  —
    Выход: отсортированный список Fraction.
    """
    pool = [Fraction(n) for n in range(-9, 10)]
    for den in range(2, 6):
        for num in range(1, den):
            pool.append(Fraction(num, den))
            pool.append(Fraction(-num, den))
    return sorted(set(pool))


CONSTANT_POOL = make_constant_pool()


def random_leaf(rng, n_inputs):
    """Случайный лист: вход или константа (поровну; без входов — только константа).

    Вход:  rng — генератор случайных чисел; n_inputs — число входов особи.
    Выход: дерево из одного узла.
    """
    if n_inputs and rng.randrange(2) == 0:
        return [tree.VAR, rng.randrange(n_inputs)]
    return [tree.CONST, rng.choice(CONSTANT_POOL)]


def random_tree(rng, n_inputs, max_depth):
    """Случайное дерево заданной предельной глубины.

    Вход:  rng — генератор случайных чисел; n_inputs — число входов особи; max_depth — предельная глубина.
    Выход: дерево глубины не больше max_depth.
    """
    if max_depth <= 1 or rng.randrange(LEAF_CHANCE) == 0:
        return random_leaf(rng, n_inputs)
    name = rng.choice(catalog.op_names())
    arity = catalog.get_operation(name).arity
    return [name] + [random_tree(rng, n_inputs, max_depth - 1) for _ in range(arity)]


def other_index(rng, current, count):
    """Случайный номер из диапазона 0..count-1, не равный текущему.

    Вход:  rng — генератор случайных чисел; current — текущий номер; count — сколько всего номеров (не меньше 2).
    Выход: целое число.
    """
    index = rng.randrange(count - 1)
    return index + 1 if index >= current else index


def changed_node(rng, node, n_inputs):
    """Узел того же типа, но с другим содержимым: другая константа, другой вход или операция той же арности.

    Вход:  rng — генератор случайных чисел; node — узел дерева; n_inputs — число входов особи.
    Выход: новый узел, отличный от исходного; аргументы операции сохраняются. Если менять нечего (единственная операция своей арности), возвращается копия исходного узла.
    """
    kind = node[0]
    if kind == tree.CONST:
        return [tree.CONST, rng.choice([value for value in CONSTANT_POOL if value != node[1]])]
    if kind == tree.VAR:
        return [tree.VAR, other_index(rng, node[1], n_inputs)] if n_inputs > 1 else random_leaf(rng, 0)
    same_arity = [name for name in catalog.op_names()
                  if name != kind and catalog.get_operation(name).arity == len(node) - 1]
    return [rng.choice(same_arity)] + node[1:] if same_arity else list(node)


def mutate_point(tree_node, rng, n_inputs):
    """Точечная мутация: один случайный узел заменяется узлом того же типа.

    Вход:  tree_node — дерево; rng — генератор случайных чисел; n_inputs — число входов особи.
    Выход: новое дерево.
    """
    path = rng.choice(tree.all_paths(tree_node))
    return tree.with_node(tree_node, path, changed_node(rng, tree.get_node(tree_node, path), n_inputs))


def mutate_subtree(tree_node, rng, n_inputs):
    """Мутация поддеревом: один случайный узел заменяется новым случайным поддеревом.

    Вход:  tree_node — дерево; rng — генератор случайных чисел; n_inputs — число входов особи.
    Выход: новое дерево.
    """
    return tree.with_node(tree_node, rng.choice(tree.all_paths(tree_node)),
                          random_tree(rng, n_inputs, SUBTREE_DEPTH))


def mutate(tree_node, rng, n_inputs):
    """Случайная мутация дерева: точечная или поддеревом.

    Вход:  tree_node — дерево; rng — генератор случайных чисел; n_inputs — число входов особи.
    Выход: новое дерево.
    """
    return rng.choice((mutate_point, mutate_subtree))(tree_node, rng, n_inputs)


def crossover(tree_a, tree_b, rng):
    """Скрещивание деревьев: случайное поддерево второго дерева вставляется на место случайного узла первого.

    Вход:  tree_a, tree_b — деревья; rng — генератор случайных чисел.
    Выход: новое дерево на основе tree_a.
    """
    return tree.with_node(tree_a, rng.choice(tree.all_paths(tree_a)),
                          tree.get_node(tree_b, rng.choice(tree.all_paths(tree_b))))


def random_individual(rng, n_inputs, n_outputs, max_depth):
    """Случайная особь: по одному случайному дереву на каждый выход.

    Вход:  rng — генератор случайных чисел; n_inputs — число входов; n_outputs — число выходов; max_depth — предельная глубина.
    Выход: особь (список деревьев).
    """
    return [random_tree(rng, n_inputs, max_depth) for _ in range(n_outputs)]


def mutate_individual(individual, rng, n_inputs):
    """Мутация особи: меняется одно случайное дерево (один выход).

    Вход:  individual — особь; rng — генератор случайных чисел; n_inputs — число входов особи.
    Выход: новая особь.
    """
    index = rng.randrange(len(individual))
    new = list(individual)
    new[index] = mutate(individual[index], rng, n_inputs)
    return new


def crossover_individuals(first, second, rng):
    """Скрещивание особей: меняется одно случайное дерево (один выход).

    Вход:  first, second — особи; rng — генератор случайных чисел.
    Выход: новая особь на основе first.
    """
    index = rng.randrange(len(first))
    new = list(first)
    new[index] = crossover(first[index], second[index], rng)
    return new
