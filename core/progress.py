"""Прогресс эволюции: взять сохранённый, начать новый, сохранить текущий и рассказать о лучшей особи.

Именно благодаря этому модулю эволюция продолжается с того места, где остановилась.
"""

import random
from fractions import Fraction

from core import evolution, exact, individual, paths, report, session, storage, tree_text
from core.exact import DataError


def say(context, text):
    """Печатает строку пользователю через канал вывода контекста.

    Вход:  context — контекст программы; text — строка.
    Выход: —
    """
    context['write'](text)


def fresh_seed():
    """Случайное начальное число для генератора; берётся у операционной системы.

    Вход:  —
    Выход: целое число.
    """
    return random.SystemRandom().getrandbits(64)


def adopt(context, loaded):
    """Запоминает состояние и генератор в контексте.

    Вход:  context — контекст программы; loaded — пара (session, rng).
    Выход: session.
    """
    context['session'], context['rng'] = loaded
    return loaded[0]


def describe_loaded(context, data):
    """Сообщает, с какого поколения продолжается эволюция и не менялись ли примеры задачи.

    Вход:  context — контекст программы (с задачей); data — данные сохранения.
    Выход: —
    """
    say(context, 'Продолжаю сохранённый прогресс: поколение ' + str(data['generation']) + '.')
    saved = data.get('task') or {}
    if saved.get('fingerprint') != context['task']['fingerprint']:
        say(context, 'Заметка: примеры в файле задачи изменились. Популяция сохранена (число входов и выходов то же), ошибка будет пересчитана.')


def load_progress(context):
    """Загружает сохранённый прогресс, если он подходит текущей задаче.

    Вход:  context — контекст программы; в нём уже должна быть задача (ключ task).
    Выход: пара (session, rng) или None, если сохранения нет или оно не подходит; о каждом решении сообщает пользователю.
    """
    path = context['state_file']
    if not path.is_file():
        return None
    task = context['task']
    try:
        data = storage.load_json(path)
    except DataError as error:
        say(context, 'Сохранённый прогресс не читается, эволюция начнётся заново: ' + str(error))
        return None
    if session.saved_shape(data) != (task['n_inputs'], task['n_outputs']):
        outdated = paths.outdated_state_path(context['root'])
        storage.replace_file(path, outdated)
        say(context, 'Сохранённый прогресс сделан для задачи с другим числом входов или выходов.')
        say(context, 'Он отложен в файл ' + str(outdated) + ', эволюция начнётся заново.')
        return None
    try:
        loaded = session.session_from_data(data, task)
    except DataError as error:
        say(context, 'Сохранённый прогресс испорчен, эволюция начнётся заново: ' + str(error))
        return None
    describe_loaded(context, data)
    return loaded


def new_progress(context):
    """Совсем новая эволюция: случайная популяция и случайное начальное число генератора.

    Вход:  context — контекст с задачей; ключ seed (целое число или None) задаёт генератор для воспроизводимых прогонов.
    Выход: пара (session, rng).
    """
    rng = random.Random(context['seed'] if context['seed'] is not None else fresh_seed())
    state = session.new_session(context['task'], evolution.PARAMS, rng)
    say(context, 'Новая эволюция: случайная популяция из ' + str(len(state['population'])) + ' особей.')
    return state, rng


def ensure_session(context):
    """Состояние для эволюции (пункт меню 1): уже открытое, загруженное из сохранения или новое.

    Вход:  context — контекст с задачей.
    Выход: session.
    """
    if context['session'] is not None:
        return context['session']
    loaded = load_progress(context)
    if loaded is None:
        loaded = new_progress(context)
    return adopt(context, loaded)


def require_session(context):
    """Состояние для остальных пунктов меню: уже открытое или загруженное из сохранения.

    Вход:  context — контекст с задачей.
    Выход: session или None, если состояния нет (тогда пользователю сказано, что сначала нужна эволюция).
    """
    if context['session'] is not None:
        return context['session']
    loaded = load_progress(context)
    if loaded is None:
        say(context, 'Нет особи для работы: сначала запустите эволюцию (пункт 1).')
        return None
    return adopt(context, loaded)


def save_progress(context):
    """Сохраняет состояние и генератор в файл автосохранения.

    Вход:  context — контекст с заполненными session и rng.
    Выход: True, если удалось; False (с сообщением), если состояния ещё нет или записать файл не получилось.
    """
    if context['session'] is None:
        return False
    try:
        storage.save_json(context['state_file'],
                          session.session_to_data(context['session'], context['rng']))
    except OSError as error:
        say(context, 'Не удалось сохранить прогресс: ' + str(error))
        return False
    return True


def best_formulas(context):
    """Лучшая особь состояния вместе с коэффициентами её формул.

    Вход:  context — контекст с заполненным session.
    Выход: пара (запись (ошибка, размер, особь), коэффициенты — результат individual.coefficients — или None, если подбор выключен).
    """
    state = context['session']
    record = evolution.best_of(state)
    return record, individual.fitted_for(record[2], state['task'], *judging(state))


def judging(state):
    """Как судить особь при параметрах состояния: пара (подбирать коэффициенты, режим точных попаданий).

    Вход:  state — session (ключ params).
    Выход: пара (True или False, целое 0, 1 или 2).
    """
    return evolution.fit_on(state['params']), evolution.exact_mode(state['params'])


def exact_hits(state, record):
    """Сколько чисел лучшая особь угадывает точно и сколько чисел сравнивается.

    Вход:  state — session (ключи task и params); record — запись (ошибка, размер, особь).
    Выход: пара целых чисел (угадано точно, всего).
    """
    misses = individual.judge_individual(record[2], state['task'], *judging(state))[1]
    compared = len(state['task']['examples']) * len(record[2])
    return compared - misses, compared


def show_best(context):
    """Печатает лучшую особь текущего состояния: число точных попаданий, ошибку, размер и формулы.

    Вход:  context — контекст с session.
    Выход: —
    """
    state = context['session']
    record, fitted = best_formulas(context)
    say(context, 'Лучшая особь (поколение ' + str(state['generation']) + '): точно ' +
        report.exact_text(*exact_hits(state, record)) + ', ошибка ' +
        exact.number_text(record[0]) + ', узлов ' + str(record[1]) + '.')
    for line in tree_text.individual_lines(record[2], fitted):
        say(context, '  ' + line)


def report_event(context, event, state, info):
    """Реагирует на событие прогона: печатает прогресс, сохраняет прогресс, сообщает о завершении.

    Вход:  context — контекст; event — имя события ("autosave", "progress" или "done"); state — состояние; info — сведения прогона (см. evolution_run.run_info).
    Выход: —
    """
    if event == 'autosave':
        save_progress(context)
    elif event == 'progress':
        say(context, report.progress_line(info, report.exact_text(*exact_hits(state, info['best']))))
    elif event == 'done':
        say(context, report.progress_line(info, report.exact_text(*exact_hits(state, info['best']))))
        say(context, 'Прогон закончен: ' + report.plural(info['generations'], ('поколение', 'поколения', 'поколений')) +
            ' за ' + exact.decimal_text(Fraction(info['nanoseconds'], report.NANOSECONDS), 2) + ' с.')
