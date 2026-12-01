"""Цикл поколений: прогон заданного числа поколений с сообщениями о прогрессе и автосохранении.

Сам модуль ничего не печатает и не пишет на диск: он лишь сообщает о событиях через on_event.
"""

import time

from core import evolution

AUTOSAVE_EVERY = 20     # через столько поколений сообщается о автосохранении
REPORT_EVERY = 10       # через столько поколений сообщается о прогрессе


def population_of(ranked):
    """Список особей из результата rank (без ошибок и размеров).

    Вход:  ranked — результат evolution.rank.
    Выход: список особей, лучшая первая.
    """
    return [record[2] for record in ranked]


def run_info(session, done, nanoseconds, best):
    """Сведения о моменте прогона, которые передаются в событии.

    Вход:  session — состояние; done — сколько поколений пройдено в этом прогоне; nanoseconds — наносекунд от начала прогона; best — лучшая запись результата rank.
    Выход: словарь: generation — номер поколения; generations — пройдено в этом прогоне; nanoseconds — время; best — запись (ошибка, размер, особь).
    """
    return {'generation': session['generation'], 'generations': done,
            'nanoseconds': nanoseconds, 'best': best}


def emit(on_event, event, session, info):
    """Передаёт событие тому, кто следит за прогоном (если такой есть).

    Вход:  on_event — функция (событие, session, сведения) или None; event — имя события; session — состояние; info — результат run_info.
    Выход: —
    """
    if on_event is not None:
        on_event(event, session, info)


def run_generations(session, rng, count, on_event=None):
    """Прогоняет count поколений, обновляя номер поколения в session.

    Вход:  session — состояние (ключи task, params, population, generation); rng — генератор случайных чисел; count — сколько поколений прогнать; on_event — функция (событие, session, сведения) или None.
    Выход: сведения о прогоне (результат run_info для события "done").
    Событие: "autosave" — пора сохранять; "progress" — пора показать прогресс; "done" — прогон закончен. При прерывании (Ctrl+C) свежая популяция всё равно остаётся в session.
    """
    task, params = session['task'], session['params']
    ranked = evolution.rank(session['population'], task, evolution.fit_on(params), evolution.exact_mode(params))
    started = time.perf_counter_ns()
    done = 0
    try:
        for _ in range(count):
            ranked = evolution.next_generation(ranked, task, params, rng)
            session['generation'] += 1
            done += 1
            if session['generation'] % AUTOSAVE_EVERY == 0:
                session['population'] = population_of(ranked)
                emit(on_event, 'autosave', session, run_info(session, done, time.perf_counter_ns() - started, ranked[0]))
            if session['generation'] % REPORT_EVERY == 0:
                emit(on_event, 'progress', session, run_info(session, done, time.perf_counter_ns() - started, ranked[0]))
    finally:
        # Держим в session самую свежую популяцию — даже если прогон прервали.
        session['population'] = population_of(ranked)
    info = run_info(session, done, time.perf_counter_ns() - started, ranked[0])
    emit(on_event, 'done', session, info)
    return info
