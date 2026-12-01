"""Главное меню: пять пунктов и обработка каждого из них.

Пункты 2–5 требуют состояния (особи); пункт 1 создаёт его, если состояния ещё нет.
"""

import functools

from core import console, evolution_run, individual, paths, progress, report, session, storage, task
from core.exact import DataError

MENU_ITEMS = (
    'Начать эволюцию',
    'Тестировать лучшую особь',
    'Сохранить лучшую особь в файл',
    'Сохранить текущую популяцию в файл',
    'Загрузить популяцию из файла',
)
EXIT_WORDS = ('выход', 'exit')
say = progress.say


def ask(context, prompt):
    """Читает строку пользователя через канал ввода контекста.

    Вход:  context — контекст программы; prompt — приглашение.
    Выход: строка.
    """
    return context['read'](prompt)


def show_menu(context):
    """Печатает главное меню.

    Вход:  context — контекст программы.
    Выход: —
    """
    say(context, '')
    say(context, 'ГЛАВНОЕ МЕНЮ')
    for number, title in enumerate(MENU_ITEMS, 1):
        say(context, str(number) + ') ' + title)
    say(context, '0) Выход')


def ensure_task(context):
    """Загружает задачу из файла один раз и хранит её в контексте.

    Вход:  context — контекст программы.
    Выход: задача или None, если файл задачи не читается (тогда пользователю показана причина).
    """
    if context['task'] is None:
        try:
            context['task'] = task.load_task(context['task_file'])
        except DataError as error:
            say(context, 'Ошибка в файле задачи: ' + str(error))
            return None
    return context['task']


def ask_path(context, prompt, default_name):
    """Спрашивает имя файла; пустой ответ означает имя по умолчанию.

    Вход:  context — контекст программы; prompt — приглашение; default_name — имя файла по умолчанию.
    Выход: Path — полный путь.
    """
    answer = ask(context, prompt).strip()
    return paths.resolve_path(context['root'], answer or default_name)


def read_inputs(context, n_inputs):
    """Читает с клавиатуры входные данные нужного размера.

    Вход:  context — контекст программы; n_inputs — сколько чисел нужно.
    Выход: список Fraction, или None, если пользователь набрал «выход».
    """
    if n_inputs == 0:
        say(context, 'У этой задачи нет входов. Enter — посчитать выходы, «выход» — в меню.')
    while True:
        line = ask(context, 'Входы> ').strip().lower()
        if line in EXIT_WORDS:
            return None
        values = [] if (line == '' and n_inputs == 0) else console.read_numbers(line)
        if values is not None and len(values) == n_inputs:
            return values
        say(context, 'Нужно ' + report.plural(n_inputs, ('число', 'числа', 'чисел')) +
            ' через пробел (например: 2 -0.5 1/3), либо «выход».')


def do_evolve(context):
    """Пункт 1: спрашивает число поколений и прогоняет эволюцию, продолжая сохранённый прогресс.

    Вход:  context — контекст программы.
    Выход: —
    """
    if ensure_task(context) is None:
        return
    count = console.read_int(ask(context, 'Сколько поколений прогнать? '))
    if count is None:
        say(context, 'Нужно целое число, начиная с 1.')
        return
    state = progress.ensure_session(context)
    say(context, 'Старт с поколения ' + str(state['generation']) + '. Задача: ' +
        report.describe_task(state['task']) + '.')
    say(context, 'Ctrl+C — прервать (прогресс сохранится).')
    try:
        evolution_run.run_generations(state, context['rng'], count,
                                      functools.partial(progress.report_event, context))
    except KeyboardInterrupt:
        say(context, '')
        say(context, 'Прервано.')
    progress.save_progress(context)
    progress.show_best(context)


def do_test_best(context):
    """Пункт 2: в цикле читает входы и печатает выходы лучшей особи, пока не введено слово «выход».

    Вход:  context — контекст программы.
    Выход: —
    """
    if ensure_task(context) is None:
        return
    state = progress.require_session(context)
    if state is None:
        return
    record, fitted = progress.best_formulas(context)
    say(context, 'Вводите входы. Для возврата в меню наберите «выход».')
    while True:
        values = read_inputs(context, state['task']['n_inputs'])
        if values is None:
            return
        say(context, 'Выходы: ' + report.outputs_line(individual.evaluate_individual(record[2], values, fitted)))


def do_save_best(context):
    """Пункт 3: сохраняет лучшую особь в обычный текстовый файл, удобный для чтения.

    Вход:  context — контекст программы.
    Выход: —
    """
    if ensure_task(context) is None:
        return
    state = progress.require_session(context)
    if state is None:
        return
    path = ask_path(context, 'Имя файла (пусто = ' + paths.BEST_DEFAULT + '): ', paths.BEST_DEFAULT)
    record, fitted = progress.best_formulas(context)
    lines = report.best_individual_lines(record, state['generation'], state['task'], fitted,
                                         report.exact_text(*progress.exact_hits(state, record)))
    try:
        storage.write_text(path, '\n'.join(lines) + '\n')
    except OSError as error:
        say(context, 'Не удалось сохранить файл: ' + str(error))
        return
    say(context, 'Сохранено: ' + str(path))


def do_save_population(context):
    """Пункт 4: сохраняет текущую популяцию (вместе с номером поколения) в файл JSON.

    Вход:  context — контекст программы.
    Выход: —
    """
    if ensure_task(context) is None:
        return
    state = progress.require_session(context)
    if state is None:
        return
    path = ask_path(context, 'Имя файла (пусто = ' + paths.POPULATION_DEFAULT + '): ', paths.POPULATION_DEFAULT)
    try:
        storage.save_json(path, session.session_to_data(state, context['rng']))
    except OSError as error:
        say(context, 'Не удалось сохранить файл: ' + str(error))
        return
    say(context, 'Сохранена популяция: ' + report.describe_population(state) + '. Файл: ' + str(path))


def do_load_population(context):
    """Пункт 5: загружает популяцию из файла JSON, если она подходит текущей задаче.

    Вход:  context — контекст программы.
    Выход: —
    """
    if ensure_task(context) is None:
        return
    path = ask_path(context, 'Имя файла популяции (пусто = ' + paths.POPULATION_DEFAULT + '): ',
                    paths.POPULATION_DEFAULT)
    try:
        data = storage.load_json(path)
    except DataError as error:
        say(context, 'Не удалось загрузить: ' + str(error))
        return
    task = context['task']
    shape = session.saved_shape(data)
    if shape is None:
        say(context, 'Это не файл сохранения программы.')
        return
    if shape != (task['n_inputs'], task['n_outputs']):
        say(context, 'Популяция не подходит: в файле особи с ' + str(shape[0]) + ' входами и ' + str(shape[1]) +
            ' выходами, а у текущей задачи ' + str(task['n_inputs']) + ' и ' + str(task['n_outputs']) + '.')
        return
    try:
        loaded = session.session_from_data(data, task)
    except DataError as error:
        say(context, 'Файл испорчен: ' + str(error))
        return
    progress.adopt(context, loaded)
    say(context, 'Загружена популяция: ' + report.describe_population(loaded[0]) + '.')
    progress.show_best(context)


def run_menu(context):
    """Пока пользователь не выйдет: показывает меню и выполняет выбранный пункт.

    Вход:  context — контекст программы.
    Выход: —
    """
    actions = {'1': do_evolve, '2': do_test_best, '3': do_save_best,
               '4': do_save_population, '5': do_load_population}
    while True:
        show_menu(context)
        choice = ask(context, 'Номер пункта: ').strip().lower()
        if choice == '0' or choice in EXIT_WORDS:
            return
        if choice not in actions:
            say(context, 'Такого пункта нет. Введите число от 1 до ' + str(len(MENU_ITEMS)) + '.')
            continue
        actions[choice](context)
