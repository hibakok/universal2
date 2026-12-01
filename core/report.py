"""Тексты для человека: описание задачи, строка прогресса и содержимое файла лучшей особи.

Здесь только форматирование; никаких вычислений и ввода-вывода.
"""

from fractions import Fraction

from core import exact, tree_text

NANOSECONDS = 10 ** 9


def plural(count, forms):
    """Выбирает нужную форму слова по числу (русские правила: 1 пример, 2 примера, 5 примеров).

    Вход:  count — целое число; forms — кортеж из трёх строк (для 1, для 2–4, для остальных).
    Выход: строка "count + форма", например "5 примеров".
    """
    if count % 10 == 1 and count % 100 != 11:
        form = forms[0]
    elif 2 <= count % 10 <= 4 and not 12 <= count % 100 <= 14:
        form = forms[1]
    else:
        form = forms[2]
    return str(count) + ' ' + form


def describe_task(task):
    """Краткое описание задачи: сколько входов, выходов и примеров.

    Вход:  task — задача.
    Выход: строка "2 входа, 1 выход, 5 примеров".
    """
    return ', '.join([
        plural(task['n_inputs'], ('вход', 'входа', 'входов')),
        plural(task['n_outputs'], ('выход', 'выхода', 'выходов')),
        plural(len(task['examples']), ('пример', 'примера', 'примеров')),
    ])


def exact_text(hits, compared):
    """Запись о том, сколько чисел формула угадала точно.

    Вход:  hits — сколько чисел совпало точно; compared — сколько чисел сравнивалось.
    Выход: строка "5 из 9".
    """
    return str(hits) + ' из ' + str(compared)


def progress_line(info, accuracy=''):
    """Строка прогресса эволюции: поколение, число точно угаданных чисел, лучшая ошибка, размер и скорость.

    Вход:  info — сведения run_info из core/evolution_run.py; accuracy — сколько чисел лучшая особь угадала точно (результат exact_text) или пустая строка, чтобы их не печатать.
    Выход: строка "Поколение 120 | точно: 3 из 9 | лучшая ошибка: 1/3 (это приблизительно 0.333333333333) | узлов: 9 | 0.012 с/поколение".
    """
    error, size, _ = info['best']
    seconds = Fraction(info['nanoseconds'], NANOSECONDS * max(1, info['generations']))
    parts = ('Поколение ' + str(info['generation']), 'точно: ' + accuracy if accuracy else '',
             'лучшая ошибка: ' + exact.number_text(error),
             'узлов: ' + str(size), exact.decimal_text(seconds, 3) + ' с/поколение')
    return ' | '.join(part for part in parts if part)


def describe_population(state):
    """Краткое описание популяции: сколько особей и на каком поколении она находится.

    Вход:  state — session (ключи population и generation).
    Выход: строка "60 особей, поколение 120".
    """
    return (plural(len(state['population']), ('особь', 'особи', 'особей')) + ', ' +
            plural(state['generation'], ('поколение', 'поколения', 'поколений')))


def outputs_line(values):
    """Строка с выходами особи: каждый выход на своём месте, точно и приблизительно.

    Вход:  values — список Fraction.
    Выход: строка "y0 = 5   y1 = 7/3 (это приблизительно 2.333333333333)".
    """
    return '   '.join('y' + str(index) + ' = ' + exact.number_text(value) for index, value in enumerate(values))


def best_individual_lines(record, generation, task, fitted=None, accuracy=''):
    """Строки текстового файла лучшей особи.

    Вход:  record — запись (ошибка, размер, особь) из результата rank; generation — номер поколения; task — задача; fitted — коэффициенты формул (результат individual.coefficients) или None; accuracy — сколько чисел особь угадала точно (результат exact_text) или пустая строка, чтобы их не печатать.
    Выход: список строк.
    """
    error, size, member = record
    lines = [
        'Лучшая особь',
        'Поколение: ' + str(generation),
        'Задача: ' + describe_task(task),
        'Средняя абсолютная ошибка: ' + exact.number_text(error),
    ]
    if accuracy:
        lines.append('Точно угадано чисел: ' + accuracy)
    lines += [
        'Число узлов во всех формулах: ' + str(size),
        'Все числа точные; в скобках — приблизительная десятичная запись.',
        'x0, x1, ... — входы; у каждой операции есть скобки.',
        '',
    ]
    return lines + tree_text.individual_lines(member, fitted)
