"""Лестница задач: какие задачи программа уже решает, а какие пока не поддаются.

    python Инструменты_ИИ/ladder.py                                  # все задачи из папки данные/задачи
    python Инструменты_ИИ/ladder.py --seeds 10 --limit 600
    python Инструменты_ИИ/ladder.py --file данные/задачи/09_модуль.txt
    python Инструменты_ИИ/ladder.py --file C:/задачи/моя.txt         # любой свой файл задачи (полный путь)

Ожидание записано в самом файле задачи строкой «# ожидание: решается» или «# ожидание: пока не решается»;
у своего файла без такой строки ожидание считается пустым и на код возврата не влияет.
Задача считается решаемой, когда не меньше 80 % попыток (из 10 — не меньше 8) находят точную формулу
за 600 поколений с обычными параметрами. Так работает главное правило развития: новая задача задана —
программа либо решает её, либо её улучшают, пока не решит; тогда ожидание меняют на «решается»,
и глубокий тест в CI следит, чтобы задача не перестала решаться.
Код возврата: 0 — все задачи с ожиданием «решается» решаются; 1 — есть откат.
"""

import argparse
import random
import sys
import time
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))      # инструменты видят core, откуда бы ни запускались

import checks
import codeinfo
from core import evolution, exact, session, task

SOLVED, UNSOLVED = checks.LADDER_EXPECTATIONS
SEEDS = 5              # попыток на задачу по умолчанию
LIMIT = 600            # предел поколений на попытку по умолчанию
COLUMNS = (28, 9, 9, 9, 14, 26)     # ширина колонок отчёта


def task_files(root):
    """Файлы задач лестницы по порядку имён.

    Вход:  root — корень репозитория.
    Выход: список Path.
    """
    return sorted((root / codeinfo.LADDER).glob('*.txt'))


def solve_time(task, seed, limit):
    """Одна попытка решить задачу: эволюция до точной формулы или до предела поколений.

    Вход:  task — задача; seed — целое число, начальное состояние генератора; limit — предел поколений.
    Выход: словарь: found — найдена ли формула с нулевой ошибкой; generations — сколько поколений прошло; error и size — лучшая запись в конце попытки; nanoseconds — сколько длилась попытка.
    """
    rng = random.Random(seed)
    state = session.new_session(task, evolution.PARAMS, rng)
    ranked = evolution.rank(state['population'], task, evolution.fit_on(state['params']),
                            evolution.exact_mode(state['params']))
    started = time.perf_counter_ns()
    generation = 0
    while ranked[0][0] != exact.ZERO and generation < limit:
        ranked = evolution.next_generation(ranked, task, state['params'], rng)
        generation += 1
    return {'found': ranked[0][0] == exact.ZERO, 'generations': generation,
            'error': ranked[0][0], 'size': ranked[0][1], 'nanoseconds': time.perf_counter_ns() - started}


def middle(found):
    """Середина упорядоченного списка: при чётном числе — верхняя из двух средних (результат всегда целый).

    Вход:  found — список целых чисел (может быть пуст).
    Выход: целое число или 0 для пустого списка.
    """
    ordered = sorted(found)
    return ordered[len(ordered) // 2] if ordered else 0


def required(seeds):
    """Сколько попыток из всех обязаны решить задачу: 80 %, округление вверх, но не больше числа попыток.

    Вход:  seeds — число попыток.
    Выход: целое число (для 10 попыток — 8, для 5 — 4).
    """
    return min(seeds, max(1, (4 * seeds + 4) // 5))


def display_name(root, path):
    """Имя файла задачи для отчёта: относительно корня репозитория, а для файла вне репозитория — как есть.

    Вход:  root — корень репозитория; path — путь к файлу задачи.
    Выход: строка.
    """
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def measure(root, files, seeds, limit):
    """Замер по списку задач: каждая запускается на зёрнах 1..seeds.

    Вход:  root — корень репозитория; files — файлы задач; seeds — число попыток на задачу; limit — предел поколений.
    Выход: список строк замера (словарей) по порядку файлов.
    """
    rows = []
    for path in files:
        made = task.load_task(path)
        attempts = [solve_time(made, seed, limit) for seed in range(1, seeds + 1)]
        found = [one['generations'] for one in attempts if one['found']]
        best = min(attempts, key=lambda pick: pick['error'])
        rows.append({
            'file': display_name(root, path), 'name': path.stem, 'expectation': checks.expectation_of(path),
            'solved': len(found), 'seeds': seeds, 'limit': limit,
            'middle': middle(found), 'worst': max(found) if found else 0, 'error': best['error'],
            'nanoseconds': sum(one['nanoseconds'] for one in attempts),
            'generations': sum(one['generations'] for one in attempts),
        })
    return rows


def is_regression(row):
    """Задача с ожиданием «решается» решена реже, чем требуется.

    Вход:  row — строка результата measure.
    Выход: True или False.
    """
    return row['expectation'] == SOLVED and row['solved'] < required(row['seeds'])


def regressions(rows):
    """Задачи с ожиданием «решается», которые решены реже, чем требуется.

    Вход:  rows — результат measure.
    Выход: список строк «имя — решено k из n, нужно не меньше r».
    """
    return [row['name'] + ' — решено ' + str(row['solved']) + ' из ' + str(row['seeds']) +
            ', нужно не меньше ' + str(required(row['seeds']))
            for row in rows if is_regression(row)]


def ms_per_generation(row):
    """Среднее время одного поколения в строке замера, в миллисекундах с одним знаком.

    Вход:  row — строка результата measure.
    Выход: строка, например "6.1".
    """
    milliseconds = Fraction(row['nanoseconds'], 10 ** 6 * max(1, row['generations']))
    return exact.decimal_text(milliseconds, 1)


def table_line(cells):
    """Строка отчёта: колонки выровнены по ширине COLUMNS, последняя колонка — без выравнивания.

    Вход:  cells — список строк (по числу колонок).
    Выход: строка.
    """
    line = ''
    for text, width in zip(cells[:-1], COLUMNS):
        line += text.ljust(width)
    return line + cells[-1]


def report(rows):
    """Отчёт о замере: таблица и итоги (что решается, где откат, что впереди).

    Вход:  rows — результат measure.
    Выход: список строк.
    """
    lines = [table_line(('Задача', 'Решено', 'Медиана', 'Худшее', 'мс/поколение', 'Лучшая ошибка', 'Ожидание'))]
    for row in rows:
        none = row['solved'] == 0
        lines.append(table_line((
            row['name'], str(row['solved']) + '/' + str(row['seeds']),
            '-' if none else str(row['middle']), '-' if none else str(row['worst']), ms_per_generation(row),
            str(row['error']) if row['solved'] < row['seeds'] else '', row['expectation'])))
    expected = [row for row in rows if row['expectation'] == SOLVED]
    lost = regressions(rows)
    lines.append('')
    lines.append('Итог: с ожиданием «решается» задач ' + str(len(expected)) + ', из них решаются ' +
                 str(sum(1 for row in expected if not is_regression(row))) +
                 '; задач «пока не решается»: ' + str(len(rows) - len(expected)) + '.')
    lines.append('Откат: ' + ('; '.join(lost) if lost else 'нет.') + ' (предел ' +
                 str(rows[0]['limit'] if rows else 0) + ' поколений на попытку)')
    lines.append('Впереди (пока не решается): ' +
                 (', '.join(row['name'] for row in rows if row['expectation'] == UNSOLVED) or 'нет таких задач') + '.')
    return lines


def main(arguments=None):
    """Запускает замер лестницы, печатает отчёт; код возврата 0, если откатов нет.

    Вход:  arguments — аргументы командной строки (по умолчанию sys.argv[1:]): --seeds, --limit, --file
           (файл задачи относительно корня репозитория или полный путь).
    Выход: код возврата: 0 или 1.
    """
    parser = argparse.ArgumentParser(description='Лестница задач: какие задачи программа уже решает.')
    parser.add_argument('--seeds', type=int, default=SEEDS, help='попыток на задачу (по умолчанию 5)')
    parser.add_argument('--limit', type=int, default=LIMIT, help='предел поколений на попытку (по умолчанию 600)')
    parser.add_argument('--file', default='', help='один файл задачи вместо всей лестницы (любой путь)')
    options = parser.parse_args(sys.argv[1:] if arguments is None else arguments)
    files = [Path(options.file) if options.file else task_files(ROOT)]
    rows = measure(ROOT, files, max(1, options.seeds), max(1, options.limit))
    for line in report(rows):
        print(line)
    return 1 if regressions(rows) else 0


if __name__ == '__main__':
    sys.exit(main())
