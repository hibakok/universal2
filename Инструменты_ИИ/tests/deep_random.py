"""Глубокий тест устойчивости (для CI): на случайных задачах и со случайными параметрами эволюция не нарушает свои правила.

Правила простые и их легко проверить на любом прогоне: лучшая особь не ухудшается по правилу порядка, популяция
не меняет размер и упорядочена, деревья не глубже предела, особи имеют столько выходов, сколько нужно задаче,
ошибка — точная дробь.
"""

import random
import unittest
from fractions import Fraction

import bootstrap   # должен идти раньше импорта core: настраивает sys.path
from core import evolution, individual, session

TASKS = 30
GENERATIONS = 40


def random_value(rng):
    """Случайное точное число: целое или дробь со знаменателем до 5.

    Вход:  rng — генератор случайных чисел.
    Выход: Fraction.
    """
    return Fraction(rng.randint(-9, 9), rng.choice((1, 1, 2, 3, 4, 5)))


def random_task(rng):
    """Случайная задача: от 0 до 3 входов, от 1 до 2 выходов, от 4 до 10 примеров.

    Вход:  rng — генератор случайных чисел.
    Выход: задача (тот же словарь, что возвращает task.load_task).
    """
    n_inputs, n_outputs = rng.randint(0, 3), rng.randint(1, 2)
    examples = [([random_value(rng) for _ in range(n_inputs)], [random_value(rng) for _ in range(n_outputs)])
                for _ in range(rng.randint(4, 10))]
    return {'n_inputs': n_inputs, 'n_outputs': n_outputs, 'examples': examples, 'fingerprint': 'случайная'}


def random_params(rng):
    """Случайные параметры эволюции в разумных пределах (вес случайных особей не нулевой).

    Вход:  rng — генератор случайных чисел.
    Выход: словарь параметров: обычные параметры с заменёнными значениями.
    """
    return dict(evolution.PARAMS, **{
        'population_size': rng.randint(10, 40),
        'elite_size': rng.randint(1, 3),
        'tournament_size': rng.randint(2, 5),
        'max_depth': rng.randint(2, 5),
        'crossover_weight': rng.randint(0, 10),
        'mutation_weight': rng.randint(0, 10),
        'random_weight': rng.randint(1, 10),
        'fit_coefficients': rng.randint(0, 1),
        'prefer_exact_hits': rng.randint(0, 2),
    })


class RandomTasksTest(unittest.TestCase):
    def test_evolution_keeps_its_rules_on_random_tasks(self):
        rng = random.Random(2026)
        for _ in range(TASKS):
            made, params = random_task(rng), random_params(rng)

            def order(record):                      # ключ порядка при таких задаче и параметрах
                error, misses = individual.judge_individual(record[2], made, evolution.fit_on(params),
                                                           evolution.exact_mode(params))
                return evolution.order_key((error, record[1], record[2], misses), evolution.exact_mode(params),
                                           len(made['examples']) * len(record[2]))

            state = session.new_session(made, params, rng)
            ranked = evolution.rank(state['population'], made, evolution.fit_on(params), evolution.exact_mode(params))
            best = order(ranked[0])
            for _ in range(GENERATIONS):
                ranked = evolution.next_generation(ranked, made, params, rng)
                self.assertLessEqual(order(ranked[0]), best)            # лучшая особь не ухудшается
                best = order(ranked[0])
            self.assertEqual(len(ranked), params['population_size'])
            self.assertEqual(ranked, sorted(ranked, key=order))
            for error, size, member in ranked:
                self.assertIsInstance(error, Fraction)
                self.assertGreaterEqual(error, 0)
                self.assertEqual(size, individual.individual_size(member))
                self.assertEqual(len(member), made['n_outputs'])
                self.assertLessEqual(individual.individual_depth(member), params['max_depth'])


if __name__ == '__main__':
    unittest.main()
