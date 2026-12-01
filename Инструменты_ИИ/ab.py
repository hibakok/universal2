"""Сравнение вариантов эволюции (A/B) на одних задачах и одних зёрнах.

    python Инструменты_ИИ/ab.py обычное prefer_exact_hits=0
    python Инструменты_ИИ/ab.py fit_coefficients=0 fit_coefficients=1 --seeds 10 --limit 600
    python Инструменты_ИИ/ab.py max_depth=4 max_depth=5 --seeds 5 --file данные/задачи/06_куб.txt
    python Инструменты_ИИ/ab.py обычное mutation_weight=60,random_weight=20      # несколько параметров через запятую

Каждый вариант — слово «имя=значение» (несколько — через запятую); слово «обычное» — параметры по умолчанию.
Все варианты прогоняются на одних зёрнах и с тем же пределом поколений, что и лестница (ladder.measure),
поэтому числа совпадают с отчётом лестницы. Вывод — таблица «задача | по каждому варианту: решено, медиана,
худшее» и итог: сколько решено попыток и у скольких задач вариант лучше.
Правило решения — в Документация/01_Методика_работы.md, раздел 8: 5 зёрен — черновой взгляд, решение — по 10.
Код возврата всегда 0, кроме непонятного варианта (тогда 1 и текст ошибки).
"""

import argparse
import sys
from fractions import Fraction
from pathlib import Path

import ladder
from core import evolution, exact

ROOT = ladder.ROOT
WIDTHS = (26, 9, 9, 9)      # ширина колонок: задача, решено, медиана, худшее
COLUMNS = ('решено', 'медиана', 'худшее')
DEFAULT = 'обычное'          # слово для варианта с параметрами по умолчанию


def parse_variant(text):
    """Параметры одного варианта: параметры по умолчанию с заменёнными значениями.

    Вход:  text — слово командной строки: «имя=значение» (несколько — через запятую) или «обычное».
    Выход: словарь параметров.
    Исключение: ValueError с понятным текстом, если имя неизвестно, значение не целое число или меньше допустимого.
    """
    params = dict(evolution.PARAMS)
    text = text.strip()
    if text == DEFAULT:
        return params
    for part in text.split(','):
        name, separator, value = part.strip().partition('=')
        digits = value.lstrip('-').isdigit()
        if not separator or name not in evolution.LIMITS or not digits:
            raise ValueError('Не понял вариант «' + text + '»: нужно «имя=значение» (например, '
                             'prefer_exact_hits=0) или слово «' + DEFAULT + '». Имена параметров: '
                             + ', '.join(evolution.PARAMS))
        if int(value) < evolution.LIMITS[name]:
            raise ValueError('Параметр ' + name + ' не бывает меньше ' + str(evolution.LIMITS[name]) +
                             ', а в варианте «' + text + '» записано ' + value + '.')
        params[name] = int(value)
    return params


def variant_name(index, text):
    """Имя варианта для отчёта: буква и то, что записано в командной строке.

    Вход:  index — номер варианта с нуля; text — слово командной строки.
    Выход: строка, например «A: обычное» или «B: fit_coefficients=0».
    """
    return chr(ord('A') + index) + ': ' + text.strip()


def run_variant(root, files, params, seeds, limit):
    """Замер лестницы с временно подменёнными параметрами эволюции.

    Вход:  root — корень репозитория; files — файлы задач; params — параметры варианта; seeds — число попыток; limit — предел поколений.
    Выход: результат ladder.measure.
    """
    saved = dict(evolution.PARAMS)
    evolution.PARAMS.update(params)
    try:
        return ladder.measure(root, files, seeds, limit)
    finally:
        evolution.PARAMS.update(saved)


def compare(root, files, texts, seeds, limit):
    """Прогоняет все варианты по очереди на одних задачах и зёрнах.

    Вход:  root — корень репозитория; files — файлы задач; texts — слова вариантов; seeds — число попыток; limit — предел поколений.
    Выход: список пар (имя варианта, результат ladder.measure).
    Исключение: ValueError от parse_variant.
    """
    variants = [(variant_name(index, text), parse_variant(text)) for index, text in enumerate(texts)]
    return [(name, run_variant(root, files, params, seeds, limit)) for name, params in variants]


def row_line(name, rows):
    """Строка таблицы: задача и по каждому варианту решено, медиана и худшее.

    Вход:  name — имя задачи; rows — результаты всех вариантов (по одной строке замера на вариант для этой задачи).
    Выход: строка.
    """
    cells = [name]
    for row in rows:
        none = row['solved'] == 0
        cells += [str(row['solved']) + '/' + str(row['seeds']), '-' if none else str(row['middle']),
                  '-' if none else str(row['worst'])]
    widths = WIDTHS[:1] + WIDTHS[1:] * len(rows)
    return ''.join(text.ljust(width) for text, width in zip(cells, widths)).rstrip()


def better(first, second):
    """Какой из двух результатов одной задачи лучше: больше решено, при равенстве — меньше медиана.

    Вход:  first, second — строки результата ladder.measure одной задачи.
    Выход: -1, 0 или 1: лучше первый, поровну, лучше второй.
    """
    for one, two in ((first['solved'], second['solved']), (-first['middle'], -second['middle'])):
        if one != two:
            return -1 if one > two else 1
    return 0


def total_line(name, rows):
    """Итог по одному варианту: сколько попыток решено и среднее время поколения.

    Вход:  name — имя варианта; rows — результат ladder.measure.
    Выход: строка «A: обычное — решено 84 из 110 попыток, 14.3 мс/поколение».
    """
    generations = sum(row['generations'] for row in rows)
    milliseconds = Fraction(sum(row['nanoseconds'] for row in rows), 10 ** 6 * max(1, generations))
    return (name + ' — решено ' + str(sum(row['solved'] for row in rows)) + ' из ' +
            str(sum(row['seeds'] for row in rows)) + ' попыток, ' + exact.decimal_text(milliseconds, 1) +
            ' мс/поколение')


def report(results):
    """Отчёт о сравнении: шапка, по строке на задачу и итог.

    Вход:  results — результат compare.
    Выход: список строк.
    """
    head = 'Задача'.ljust(WIDTHS[0]) + ''.join(
        (name[0] + ' ' + text).ljust(width)
        for name, _ in results for text, width in zip(COLUMNS, WIDTHS[1:]))
    lines = [head + '  (' + ' | '.join(name for name, _ in results) + ')']
    for index, row in enumerate(results[0][1]):
        lines.append(row_line(row['name'], [rows[index] for _, rows in results]))
    lines.append('')
    for name, rows in results:
        lines.append(total_line(name, rows))
    if len(results) == 2:
        wins = [better(one, two) for one, two in zip(results[0][1], results[1][1])]
        lines.append('Лучше задач: ' + results[0][0] + ' — ' + str(wins.count(-1)) + ', ' + results[1][0] +
                     ' — ' + str(wins.count(1)) + ', поровну — ' + str(wins.count(0)) + '.')
    lines.append('Время поколения — справочно (зависит от загрузки процессора); решение принимают «решено» и «медиана».')
    return lines


def variant_files(option):
    """Файлы задач для сравнения: вся лестница или один файл.

    Вход:  option — значение ключа --file (пустая строка — вся лестница).
    Выход: список Path.
    """
    return [Path(option)] if option else ladder.task_files(ROOT)


def main(arguments=None):
    """Запускает сравнение вариантов, печатает отчёт.

    Вход:  arguments — аргументы командной строки (по умолчанию sys.argv[1:]): варианты, --seeds, --limit, --file.
    Выход: код возврата: 0 — отчёт напечатан; 1 — вариант записан непонятно (текст ошибки напечатан).
    """
    parser = argparse.ArgumentParser(description='Сравнение вариантов эволюции на одних задачах и зёрнах.')
    parser.add_argument('variants', nargs='+', help='варианты: имя=значение (через запятую) или «обычное»')
    parser.add_argument('--seeds', type=int, default=ladder.SEEDS, help='попыток на задачу (по умолчанию 5)')
    parser.add_argument('--limit', type=int, default=ladder.LIMIT, help='предел поколений на попытку (по умолчанию 600)')
    parser.add_argument('--file', default='', help='один файл задачи вместо всей лестницы (любой путь)')
    options = parser.parse_args(sys.argv[1:] if arguments is None else arguments)
    files = variant_files(options.file)
    try:
        results = compare(ROOT, files, options.variants, max(1, options.seeds), max(1, options.limit))
    except ValueError as error:
        print(str(error))
        return 1
    for line in report(results):
        print(line)
    return 0


if __name__ == '__main__':
    sys.exit(main())
