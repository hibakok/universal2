"""Особь: выходы на данных входах, точная ошибка на задаче и размер.

Задача (task) — словарь:
    n_inputs   число входов
    n_outputs  число выходов
    examples   список пар (входы, выходы), оба — списки Fraction
    fingerprint отпечаток файла задачи (строка)

Коэффициенты. К формуле каждого выхода подбираются множитель a и сдвиг b (core/fit.py): ответ равен a*формула + b.
Поэтому эволюция ищет только формулу, а два числа подбираются сами. Когда включено правило точных попаданий
(evolution.exact_mode), каждый выход судится в лучшем из двух видов — как есть или с коэффициентами (judge_output).
Коэффициенты не хранятся в особи: они всегда вычисляются заново по примерам задачи.
"""

from core import fit, tree
from core.exact import ZERO


def output_values(individual, index, task):
    """Числа, которые формула одного выхода даёт на всех примерах задачи.

    Вход:  individual — особь; index — номер выхода; task — задача.
    Выход: список Fraction.
    """
    return [tree.evaluate(individual[index], inputs) for inputs, _ in task['examples']]


def target_values(task, index):
    """Нужные числа одного выхода на всех примерах задачи.

    Вход:  task — задача; index — номер выхода.
    Выход: список Fraction.
    """
    return [targets[index] for _, targets in task['examples']]


def output_judgement(values, targets, pair):
    """Судьба одного выхода при заданных коэффициентах: сумма отклонений и число чисел, угаданных неточно.

    Вход:  values — числа формулы на примерах; targets — нужные числа той же длины; pair — пара (множитель, сдвиг).
    Выход: пара (Fraction — сумма модулей отклонений, целое — число несовпадений).
    """
    total, misses = ZERO, 0
    for value, target in zip(values, targets):
        gap = abs(pair[0] * value + pair[1] - target)
        total += gap
        misses += 1 if gap != ZERO else 0
    return total, misses


def form_cost(plus, misses, mode):
    """Мера вида формулы, по которой выбирается лучший из двух видов: такая же, как в порядке особей (evolution.order_key).

    Вход:  plus — сумма модулей отклонений; misses — число несовпадений; mode — режим точных попаданий (evolution.exact_mode).
    Выход: в режиме 1 — пара (число несовпадений, сумма отклонений); иначе — сумма отклонений плюс число несовпадений.
    """
    return (misses, plus) if mode == 1 else plus + misses


def judge_output(values, targets, fit_on, mode):
    """Коэффициенты, в которых судится один выход, и судьба формулы в них.

    Формула сравнивается в двух видах — как есть и с подобранными коэффициентами — и берётся тот, который лучше
    по мере form_cost. Так формула, угадавшая часть примеров точно, не проигрывает гладкой подгонке, не угадавшей
    ни одного числа. Без правила точных попаданий берётся вид с коэффициентами.

    Вход:  values — числа формулы на примерах; targets — нужные числа той же длины; fit_on — подбирать коэффициенты; mode — режим точных попаданий (0, 1 или 2).
    Выход: тройка (пара коэффициентов, сумма модулей отклонений, число несовпадений).
    """
    pair = fit.affine_fit(values, targets) if fit_on else fit.PLAIN
    plus, misses = output_judgement(values, targets, pair)
    if mode and fit_on:
        plain_plus, plain_misses = output_judgement(values, targets, fit.PLAIN)
        if form_cost(plain_plus, plain_misses, mode) < form_cost(plus, misses, mode):
            return fit.PLAIN, plain_plus, plain_misses
    return pair, plus, misses


def coefficients(individual, task, fit_on=True, mode=0):
    """Пары (множитель, сдвиг) для каждого выхода особи — те, в которых эволюция судила эту особь.

    Вход:  individual — особь; task — задача; fit_on — подбирать коэффициенты; mode — режим точных попаданий (evolution.exact_mode).
    Выход: список пар Fraction, по одной на выход.
    """
    return [judge_output(output_values(individual, index, task), target_values(task, index), fit_on, mode)[0]
            for index in range(len(individual))]


def fitted_for(individual, task, fit_on, mode=0):
    """Коэффициенты особи при включённом подборе; None, если подбор выключен (формула берётся как есть).

    Вход:  individual — особь; task — задача; fit_on — True или False; mode — режим точных попаданий (evolution.exact_mode).
    Выход: список пар Fraction или None.
    """
    return coefficients(individual, task, fit_on, mode) if fit_on else None


def evaluate_individual(individual, inputs, fitted=None):
    """Выходы особи на данных входах: каждое дерево вычисляется отдельно, затем умножается на множитель и сдвигается.

    Вход:  individual — особь; inputs — список Fraction; fitted — пары (множитель, сдвиг) от coefficients или None (формула берётся как есть).
    Выход: список Fraction по одному на каждый выход.
    """
    values = [tree.evaluate(one, inputs) for one in individual]
    if fitted is None:
        return values
    return [pair[0] * value + pair[1] for value, pair in zip(values, fitted)]


def judge_individual(individual, task, fit_on=True, mode=0):
    """Судьба особи на задаче: средняя абсолютная ошибка и число чисел, которые формула не угадала точно.

    Второе число нужно отбору (core/evolution.py, order_key): формула, угадавшая часть примеров точно,
    ценнее гладкого приближения, которое не угадало ни одного числа. Каждый выход судится отдельно (judge_output).

    Вход:  individual — особь; task — задача; fit_on — True, чтобы судить формулу с подобранными коэффициентами; False — как есть; mode — режим точных попаданий (evolution.exact_mode).
    Выход: пара: Fraction — средняя абсолютная ошибка; целое — сколько сравниваемых чисел отличались от нужных.
    """
    total, misses, count = ZERO, 0, 0
    for index in range(len(individual)):
        _, plus, failed = judge_output(output_values(individual, index, task), target_values(task, index),
                                       fit_on, mode)
        total, misses, count = total + plus, misses + failed, count + len(task['examples'])
    return total / count, misses


def individual_error(individual, task, fit_on=True):
    """Средняя абсолютная ошибка особи на всех примерах задачи.

    Вход:  individual — особь; task — задача; fit_on — True, чтобы судить формулу с подобранными коэффициентами; False — как есть.
    Выход: Fraction — сумма модулей отклонений, делённая на число сравниваемых чисел; ноль означает полное совпадение.
    """
    return judge_individual(individual, task, fit_on)[0]


def individual_size(individual):
    """Суммарное число узлов во всех деревьях особи.

    Вход:  individual — особь.
    Выход: целое число, не меньшее 1.
    """
    return sum(tree.size(one) for one in individual)


def individual_depth(individual):
    """Наибольшая глубина среди деревьев особи.

    Вход:  individual — особь.
    Выход: целое число, не меньшее 1.
    """
    return max(tree.depth(one) for one in individual)
