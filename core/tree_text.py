"""Дерево и особь в виде текста для человека: экран и файл лучшей особи.

Запись однозначная: у каждой операции есть скобки, поэтому формулу легко прочесть.
"""

from core import fit, tree


def node_text(node):
    """Текст формулы для одного узла дерева.

    Вход:  node — дерево.
    Выход: строка: "3", "x0", "(x0 + 2)"; операция с иным числом аргументов печатается как "имя(a, b, ...)".
    """
    kind = node[0]
    if kind == tree.CONST:
        return str(node[1])
    if kind == tree.VAR:
        return 'x' + str(node[1])
    parts = [argument_text(child) for child in tree.children(node)]
    if len(parts) == 2:
        return '(' + parts[0] + ' ' + kind + ' ' + parts[1] + ')'
    return kind + '(' + ', '.join(parts) + ')'


def argument_text(node):
    """Текст аргумента операции; дробь и отрицательное число берутся в скобки, чтобы не получалось «1 / 4/5» или «- -1/2».

    Вход:  node — дерево.
    Выход: строка, например "x0", "2", "(-1/2)", "(4/5)" или "(x0 + 1)".
    """
    text = node_text(node)
    if text.startswith('(') and text.endswith(')'):
        return text
    return '(' + text + ')' if ('-' in text or '/' in text) else text


def output_text(node, pair):
    """Текст одного выхода с коэффициентами: множитель и сдвиг печатаются, только когда они не тривиальны.

    Вход:  node — дерево выхода; pair — пара (множитель, сдвиг) Fraction от подбора (core/fit.py).
    Выход: строка, например "x0", "(x0 + 3)", "(3 * x0)", "((1/2) * (x0 + 5))", "(-1)".
    """
    scale, shift = pair
    if scale == 0:
        return argument_text([tree.CONST, shift])
    core = argument_text(node)
    if scale == 1:
        return node_text(node) if shift == 0 else '(' + core + ' + ' + argument_text([tree.CONST, shift]) + ')'
    scaled = '(' + argument_text([tree.CONST, scale]) + ' * ' + core + ')'
    return scaled if shift == 0 else '(' + scaled + ' + ' + argument_text([tree.CONST, shift]) + ')'


def individual_lines(individual, fitted=None):
    """Формулы всех выходов особи.

    Вход:  individual — особь (список деревьев); fitted — пары (множитель, сдвиг) от individual.coefficients или None (формула как есть).
    Выход: список строк "Выход 0 = (x0 + 2)".
    """
    pairs = fitted if fitted is not None else [fit.PLAIN] * len(individual)
    return ['Выход ' + str(index) + ' = ' + output_text(one, pair)
            for index, (one, pair) in enumerate(zip(individual, pairs))]
