"""Состояние программы (session): что эволюция уже сделала и на чём остановилась.

session — словарь:
    task        задача (см. core/task.py)
    params      параметры эволюции (см. core/evolution.py)
    generation  сколько поколений пройдено
    population  список особей, лучшая первая
Файл сохранения содержит те же данные, но вместо задачи — её краткое описание, плюс состояние генератора случайных чисел.
"""

import random

from core import evolution, storage, tree, tree_random
from core.exact import DataError


def new_session(task, params, rng):
    """Состояние для только что начатой эволюции: случайная популяция и нулевое поколение.

    Вход:  task — задача; params — параметры эволюции; rng — генератор случайных чисел.
    Выход: session.
    """
    population = []
    for _ in range(params['population_size']):
        population.append(random_individual_for(task, params, rng))
    return {'task': task, 'params': dict(params), 'generation': 0, 'population': population}


def random_individual_for(task, params, rng):
    """Случайная особь, подходящая задаче по числу входов и выходов.

    Вход:  task — задача; params — параметры эволюции; rng — генератор случайных чисел.
    Выход: особь.
    """
    return tree_random.random_individual(rng, task['n_inputs'], task['n_outputs'], params['max_depth'])


def rng_to_data(rng):
    """Состояние генератора случайных чисел в виде данных для JSON.

    Вход:  rng — генератор random.Random.
    Выход: список, пригодный для json.dumps.
    """
    version, integers, gauss = rng.getstate()
    return [version, list(integers), gauss]


def rng_from_data(data):
    """Генератор случайных чисел, восстановленный из данных JSON.

    Вход:  data — результат rng_to_data.
    Выход: random.Random, продолжающий ту же случайную последовательность.
    Исключение: DataError, если данные испорчены.
    """
    try:
        rng = random.Random()
        rng.setstate((int(data[0]), tuple(int(x) for x in data[1]), data[2]))
    except (TypeError, ValueError, IndexError, RuntimeError):
        raise DataError('состояние генератора случайных чисел испорчено') from None
    return rng


def session_to_data(session, rng):
    """Состояние в виде данных для JSON.

    Вход:  session — состояние; rng — генератор случайных чисел.
    Выход: словарь, пригодный для json.dumps.
    """
    task = session['task']
    return {
        'format': storage.FORMAT_VERSION,
        'generation': session['generation'],
        'task': {'n_inputs': task['n_inputs'], 'n_outputs': task['n_outputs'],
                 'n_examples': len(task['examples']), 'fingerprint': task['fingerprint']},
        'params': dict(session['params']),
        'rng': rng_to_data(rng),
        'population': [[tree.tree_to_data(one) for one in member] for member in session['population']],
    }


def saved_shape(data):
    """Число входов и выходов особей в сохранении.

    Вход:  data — данные из файла сохранения.
    Выход: кортеж (n_inputs, n_outputs) или None, если файл устроен не как сохранение.
    """
    if not isinstance(data, dict) or data.get('format') != storage.FORMAT_VERSION:
        return None
    task = data.get('task')
    if not isinstance(task, dict) or 'n_inputs' not in task or 'n_outputs' not in task:
        return None
    return (task['n_inputs'], task['n_outputs'])


def population_from_data(data, n_inputs, n_outputs):
    """Популяция из данных JSON с проверкой каждого дерева.

    Вход:  data — данные из файла сохранения; n_inputs, n_outputs — размеры задачи, для которой популяция предназначена.
    Выход: список особей.
    Исключение: DataError с описанием первой найденной неполадки.
    """
    members = data.get('population')
    if not isinstance(members, list) or not members:
        raise DataError('в сохранении нет популяции')
    population = []
    for number, member in enumerate(members, 1):
        if not isinstance(member, list) or len(member) != n_outputs:
            raise DataError('особь ' + str(number) + ' в сохранении имеет не ' + str(n_outputs) + ' выходов')
        try:
            population.append([tree.tree_from_data(one, n_inputs) for one in member])
        except DataError as error:
            raise DataError('особь ' + str(number) + ': ' + str(error)) from None
    return population


def session_from_data(data, task):
    """Состояние из данных JSON; задача берётся текущая, а популяция — из сохранения.

    Вход:  data — данные из файла сохранения; task — текущая задача (число входов и выходов должно совпадать, см. saved_shape).
    Выход: пара (session, rng).
    Исключение: DataError с описанием неполадки.
    """
    generation = data.get('generation')
    if type(generation) is not int or generation < 0:
        raise DataError('номер поколения в сохранении испорчен')
    full_params = evolution.clean_params(data.get('params'))
    population = population_from_data(data, task['n_inputs'], task['n_outputs'])
    session = {'task': task, 'params': full_params, 'generation': generation, 'population': population}
    return session, rng_from_data(data.get('rng'))
