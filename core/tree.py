"""Дерево — представление одной формулы; особь состоит из нескольких деревьев (по одному на выход).

Узел — это список:
    ["c", Fraction]        константа
    ["x", номер]           вход особи с этим номером
    [имя, потомок, ...]    операция из каталога, за именем следуют её аргументы
Деревья никогда не меняются на месте: функции вида with_* строят новое дерево.
"""

from core import catalog
from core.exact import DataError, parse_number

CONST, VAR = 'c', 'x'


def children(node):
    """Аргументы узла.

    Вход:  node — узел дерева.
    Выход: список узлов-потомков; у константы и у входа он пуст.
    """
    if node[0] in (CONST, VAR):
        return []
    return node[1:]


def size(node):
    """Число узлов в дереве.

    Вход:  node — дерево.
    Выход: целое число, не меньшее 1.
    """
    return 1 + sum(size(child) for child in children(node))


def depth(node):
    """Глубина дерева: число уровней от корня до самого далёкого листа.

    Вход:  node — дерево.
    Выход: целое число, не меньшее 1.
    """
    return 1 + max([depth(child) for child in children(node)] or [0])


def all_paths(node):
    """Пути ко всем узлам дерева.

    Вход:  node — дерево.
    Выход: список кортежей; пустой кортеж — сам корень, (1, 0) — первый аргумент второго аргумента корня.
    """
    result = [()]
    for index, child in enumerate(children(node)):
        for path in all_paths(child):
            result.append((index,) + path)
    return result


def get_node(node, path):
    """Узел дерева по пути.

    Вход:  node — дерево; path — кортеж номеров аргументов (см. all_paths).
    Выход: узел дерева.
    """
    for index in path:
        node = node[index + 1]
    return node


def with_node(node, path, replacement):
    """Копия дерева, в которой узел по пути заменён на новое поддерево.

    Вход:  node — дерево; path — кортеж номеров аргументов; replacement — новое поддерево.
    Выход: новое дерево; исходное дерево не изменяется.
    """
    if not path:
        return replacement
    index = path[0]
    copy = list(node)
    copy[index + 1] = with_node(node[index + 1], path[1:], replacement)
    return copy


def evaluate(node, inputs):
    """Точное значение дерева на данных входах.

    Вход:  node — дерево; inputs — список Fraction (входы особи).
    Выход: Fraction.
    """
    kind = node[0]
    if kind == CONST:
        return node[1]
    if kind == VAR:
        return inputs[node[1]]
    values = [evaluate(child, inputs) for child in node[1:]]
    return catalog.get_operation(kind).function(*values)


def tree_to_data(node):
    """Дерево в виде данных для JSON: константы записываются строками.

    Вход:  node — дерево.
    Выход: вложенные списки, пригодные для json.dumps.
    """
    if node[0] == CONST:
        return [CONST, str(node[1])]
    if node[0] == VAR:
        return [VAR, node[1]]
    return [node[0]] + [tree_to_data(child) for child in children(node)]


def tree_from_data(data, n_inputs):
    """Дерево из данных JSON с проверкой каждой части.

    Вход:  data — вложенные списки; n_inputs — сколько входов у особи (для проверки номеров).
    Выход: дерево.
    Исключение: DataError с описанием первой найденной неполадки.
    """
    if type(data) is not list or not data:
        raise DataError("узел дерева должен быть непустым списком")
    kind = data[0]
    if kind == CONST:
        if len(data) != 2 or type(data[1]) is not str:
            raise DataError("константа записана неверно: " + repr(data))
        return [CONST, parse_number(data[1])]
    if kind == VAR:
        if len(data) != 2 or type(data[1]) is not int or not 0 <= data[1] < n_inputs:
            raise DataError("номер входа вне допустимых значений: " + repr(data))
        return [VAR, data[1]]
    arity = catalog.get_operation(kind).arity
    if len(data) != arity + 1:
        raise DataError("у операции " + repr(kind) + " неверное число аргументов: " + repr(data))
    return [kind] + [tree_from_data(child, n_inputs) for child in data[1:]]
