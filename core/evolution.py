"""Эволюция: оценка популяции, отбор и получение одного поколения.

Особь с меньшей ошибкой лучше; при равной ошибке лучше та, что короче.
Правило точных попаданий (параметр prefer_exact_hits, режимы в exact_mode) ставит вперёд формулы, угадывающие
числа точно: по-жёсткому (сначала число попаданий, потом ошибка) или по-мягкому (к ошибке прибавляется единица
штрафа за каждое несовпадение). Каждая формула судится в лучшем из двух видов — как есть или с подобранными
коэффициентами (individual.judge_output): так кусочек будущей формулы, верный на части примеров, не проигрывает
гладкому приближению, которое не угадало ни одного числа.
Популяция хранится как результат rank: список записей (ошибка, размер, особь), лучшая запись первая.
"""

from fractions import Fraction

from core import individual, tree_random

PARAMS = {
    'population_size': 60,     # особей в популяции
    'elite_size': 2,           # лучшие особи переходят в следующее поколение без изменений
    'tournament_size': 4,      # сколько особей соревнуются за право стать родителем
    'max_depth': 5,            # предельная глубина деревьев особи
    'crossover_weight': 50,    # вес способа «скрещивание» (любые целые веса)
    'mutation_weight': 40,     # вес способа «мутация»
    'random_weight': 10,       # вес способа «свежая случайная особь»
    'fit_coefficients': 1,     # 1 — к каждой формуле подбираются множитель и сдвиг (core/fit.py); 0 — формула судится как есть
    'prefer_exact_hits': 2,    # 0 — только ошибка; 1 — сначала число точно угаданных чисел; 2 — по единице штрафа за каждое несовпадение (обычный режим, лучший по замеру)
}

LIMITS = {                    # наименьшее допустимое значение каждого параметра
    'population_size': 2,
    'elite_size': 1,
    'tournament_size': 1,
    'max_depth': 1,
    'crossover_weight': 0,
    'mutation_weight': 0,
    'random_weight': 0,
    'fit_coefficients': 0,
    'prefer_exact_hits': 0,
}
WEIGHTS = ('crossover_weight', 'mutation_weight', 'random_weight')


def clean_params(saved):
    """Параметры эволюции из сохранения, из которых отброшены значения, способные сломать эволюцию.

    Вход:  saved — словарь params из файла сохранения (содержимое любое, даже испорченное) или None.
    Выход: копия PARAMS, в которой заменены лишь те ключи, у которых в saved целое число в допустимых пределах; если все веса равны нулю, веса берутся обычные.
    """
    values = saved if isinstance(saved, dict) else {}
    params = dict(PARAMS)
    for name, lowest in LIMITS.items():
        value = values.get(name)
        if type(value) is int and value >= lowest:
            params[name] = value
    if sum(params[name] for name in WEIGHTS) == 0:
        for name in WEIGHTS:
            params[name] = PARAMS[name]
    return params


def fit_on(params):
    """Подбираются ли коэффициенты формул при таких параметрах эволюции.

    Вход:  params — параметры эволюции.
    Выход: True или False.
    """
    return params['fit_coefficients'] != 0


def exact_mode(params):
    """Как отбор учитывает точные попадания: 0 — никак, 1 — сначала их число и только потом ошибка, 2 — к ошибке прибавляется по единице за каждое несовпадение.

    Вход:  params — параметры эволюции.
    Выход: целое число 0, 1 или 2 (значения больше 2 считаются как 2).
    """
    return min(params['prefer_exact_hits'], 2)


def order_key(record, mode, count):
    """Ключ порядка особи: популяция сортируется по нему от лучшей к худшей.

    Режим 0 — (ошибка, размер). Режим 1 — (число несовпадений, ошибка, размер). Режим 2 — (ошибка + число
    несовпадений / count, размер): каждое число стоит свой модуль отклонения и ещё единицу, если оно не угадано точно.

    Вход:  record — запись (ошибка, размер, особь, число не угаданных точно чисел); mode — режим (exact_mode); count — сколько чисел сравнивалось у этой особи.
    Выход: кортеж: меньше — лучше.
    """
    error, size, misses = record[0], record[1], record[3]
    if mode == 1:
        return (misses, error, size)
    if mode == 2:
        return (error + Fraction(misses, count), size)
    return (error, size)


def rank(population, task, fit=True, mode=0):
    """Расставляет особи по качеству: лучшая запись первая.

    Вход:  population — список особей; task — задача; fit — судить формулы с подобранными коэффициентами (True) или как есть; mode — режим точных попаданий (exact_mode).
    Выход: список записей (ошибка, размер, особь).
    """
    judged = []
    for one in population:
        error, misses = individual.judge_individual(one, task, fit, mode)
        judged.append((error, individual.individual_size(one), one, misses))
    count = len(task['examples']) * len(population[0]) if population else 1
    judged.sort(key=lambda record: order_key(record, mode, count))
    return [record[:3] for record in judged]


def best_of(state):
    """Лучший представитель состояния: запись (ошибка, размер, особь), стоящая в популяции первой.

    Вход:  state — session (ключи population, task, params).
    Выход: запись.
    """
    return rank(state['population'], state['task'], fit_on(state['params']), exact_mode(state['params']))[0]


def tournament_select(ranked, rng, tournament_size):
    """Отбор турниром: из нескольких случайных особей побеждает лучшая.

    Вход:  ranked — результат rank; rng — генератор случайных чисел; tournament_size — число особей в турнире.
    Выход: особь.
    """
    # Записи уже упорядочены, поэтому лучшая из выбранных — та, у которой меньший номер.
    best_index = min(rng.randrange(len(ranked)) for _ in range(tournament_size))
    return ranked[best_index][2]


def choose_mode(rng, params):
    """Выбирает способ появления потомка; веса способов — целые числа из параметров.

    Вход:  rng — генератор случайных чисел; params — параметры эволюции.
    Выход: строка "crossover", "mutation" или "random".
    """
    total = params['crossover_weight'] + params['mutation_weight'] + params['random_weight']
    point = rng.randrange(total)
    if point < params['crossover_weight']:
        return 'crossover'
    if point < params['crossover_weight'] + params['mutation_weight']:
        return 'mutation'
    return 'random'


def make_child(ranked, rng, task, params):
    """Новый потомок: скрещивание, мутация или свежая случайная особь.

    Вход:  ranked — результат rank; rng — генератор случайных чисел; task — задача; params — параметры эволюции.
    Выход: особь глубины не больше params["max_depth"]; слишком глубокий результат заменяется родителем.
    """
    mode = choose_mode(rng, params)
    parent = tournament_select(ranked, rng, params['tournament_size'])
    if mode == 'crossover':
        second = tournament_select(ranked, rng, params['tournament_size'])
        child = tree_random.crossover_individuals(parent, second, rng)
    elif mode == 'mutation':
        child = tree_random.mutate_individual(parent, rng, task['n_inputs'])
    else:
        parent = None
        child = tree_random.random_individual(rng, task['n_inputs'], task['n_outputs'], params['max_depth'])
    if parent is not None and individual.individual_depth(child) > params['max_depth']:
        child = parent
    return child


def next_generation(ranked, task, params, rng):
    """Новое поколение: элита сохраняется, остальные места заполняются потомками.

    Вход:  ranked — результат rank; task — задача; params — параметры эволюции; rng — генератор случайных чисел.
    Выход: новый результат rank той же длины; его лучшая особь не хуже прежней по ключу order_key.
    """
    members = [record[2] for record in ranked[:params['elite_size']]]
    while len(members) < len(ranked):
        members.append(make_child(ranked, rng, task, params))
    return rank(members, task, fit_on(params), exact_mode(params))
