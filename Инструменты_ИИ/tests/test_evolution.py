"""Эволюция: точная ошибка, порядок в популяции, одно поколение, цикл поколений, сходимость, работа после нуля."""

import random
import unittest
from fractions import Fraction

import bootstrap   # должен идти раньше импорта core: настраивает sys.path
from core import evolution, evolution_run, fit, individual, session, tree
from core.tree_random import random_individual

import helpers

SQUARE = helpers.make_task([str(x) + ' | ' + str(Fraction(x * x) + Fraction(1, 2)) for x in range(-3, 4)])
SMALL = dict(evolution.PARAMS, population_size=20, elite_size=2, tournament_size=3, max_depth=4)
ONE = [[tree.CONST, Fraction(1)]]
TWO = [[tree.CONST, Fraction(2)]]
THREE = [[tree.CONST, Fraction(3)]]


class ErrorTest(unittest.TestCase):
    def test_mean_absolute_error_is_exact(self):
        made = helpers.make_task(['1 | 1', '2 | 4'])
        member = [['+', [tree.VAR, 0], [tree.CONST, Fraction(0)]]]           # предсказывает x0
        self.assertEqual(individual.individual_error(member, made, fit_on=False), Fraction(1))   # (0 + 2) / 2
        self.assertEqual(individual.individual_error(member, made), Fraction(0))    # с коэффициентами 3*x0 - 2

    def test_error_is_averaged_over_all_outputs(self):
        made = helpers.make_task(['1 | 0 0', '2 | 0 0'])
        member = [[tree.CONST, Fraction(1)], [tree.CONST, Fraction(0)]]      # выход 0 всегда ошибается на 1
        self.assertEqual(individual.individual_error(member, made, fit_on=False), Fraction(1, 2))

    def test_fitted_error_stays_only_where_points_are_not_on_a_line(self):
        made = helpers.make_task(['1 | 2', '2 | 4', '3 | 5'])
        member = [[tree.VAR, 0]]
        self.assertEqual(individual.coefficients(member, made), [(Fraction(3, 2), Fraction(2, 3))])
        self.assertEqual(individual.individual_error(member, made), Fraction(2, 9))   # (1/6 + 1/3 + 1/6) / 3
        self.assertEqual(individual.evaluate_individual(member, [Fraction(4)], [(Fraction(3, 2), Fraction(2, 3))]),
                         [Fraction(20, 3)])

    def test_size_and_depth_of_individual(self):
        member = [['+', [tree.VAR, 0], [tree.VAR, 0]], [tree.CONST, Fraction(1)]]
        self.assertEqual(individual.individual_size(member), 4)
        self.assertEqual(individual.individual_depth(member), 2)

    def test_each_output_is_judged_in_its_best_form(self):
        # Кусочная формула if(x0 < 2, x0, 9) угадывает 3 числа из 4; с коэффициентами она не угадала бы ни одного.
        made = helpers.make_task(['1 | 1', '2 | 4', '3 | 9', '0 | 0'])
        partly = [['if', ['<', [tree.VAR, 0], [tree.CONST, Fraction(2)]], [tree.VAR, 0], [tree.CONST, Fraction(9)]]]
        smooth = [[tree.VAR, 0]]                                            # с коэффициентами 3*x0 - 1: без единого точного числа
        self.assertEqual(individual.judge_individual(partly, made, False), (Fraction(5, 4), 1))
        for mode in (1, 2):                                                  # в обоих режимах формула остаётся как есть
            self.assertEqual(individual.judge_individual(partly, made, True, mode), (Fraction(5, 4), 1))
        self.assertEqual(individual.judge_individual(partly, made, True, 0)[1], 4)       # без правила — с коэффициентами
        self.assertEqual(individual.judge_individual(smooth, made, True, 1), (Fraction(2), 2))   # жёстко: точность важнее ошибки
        self.assertEqual(individual.judge_individual(smooth, made, True, 2), (Fraction(1), 4))   # мягко: 4 < 8 + 2 - 4
        self.assertEqual(individual.judge_individual(smooth, made, True, 0), (Fraction(1), 4))
        self.assertEqual(individual.judge_individual([['*', [tree.VAR, 0], [tree.VAR, 0]]], made, True, 1),
                         (Fraction(0), 0))

    def test_coefficients_belong_to_the_form_in_which_the_output_was_judged(self):
        made = helpers.make_task(['1 | 1', '2 | 4', '3 | 9', '0 | 0'])
        partly = [['if', ['<', [tree.VAR, 0], [tree.CONST, Fraction(2)]], [tree.VAR, 0], [tree.CONST, Fraction(9)]]]
        smooth = [[tree.VAR, 0]]
        for mode in (1, 2):
            self.assertEqual(individual.coefficients(partly, made, True, mode), [fit.PLAIN])
        self.assertEqual(individual.coefficients(smooth, made, True, 1), [fit.PLAIN])
        self.assertEqual(individual.coefficients(smooth, made, True, 2), [(Fraction(3), Fraction(-1))])
        self.assertEqual(individual.coefficients(partly, made, True, 0), [(Fraction(206, 291), Fraction(40, 291))])
        self.assertEqual(individual.fitted_for(smooth, made, False, 1), None)
        self.assertEqual(individual.judge_output([Fraction(1), Fraction(9), Fraction(9), Fraction(0)],
                                                 [Fraction(1), Fraction(4), Fraction(9), Fraction(0)], True, 2),
                         (fit.PLAIN, Fraction(5), 1))


class RankTest(unittest.TestCase):
    def test_sorted_by_error_then_size(self):
        zero_big = [['+', [tree.CONST, Fraction(1)], [tree.CONST, Fraction(0)]]]
        zero_small = [[tree.CONST, Fraction(1)]]
        worse = [[tree.CONST, Fraction(5)]]
        ranked = evolution.rank([worse, zero_big, zero_small], helpers.make_task(['5 | 1']), fit=False)
        self.assertEqual([record[2] for record in ranked], [zero_small, zero_big, worse])
        self.assertEqual([record[0] for record in ranked], [Fraction(0), Fraction(0), Fraction(4)])
        self.assertEqual([record[1] for record in ranked], [1, 3, 1])

    def test_fitted_rank_makes_any_formula_exact_on_one_example(self):
        # Один пример всегда лежит на какой-нибудь прямой: с коэффициентами любая формула точна, побеждает простейшая.
        zero_big = [['+', [tree.CONST, Fraction(1)], [tree.CONST, Fraction(0)]]]
        zero_small = [[tree.CONST, Fraction(1)]]
        worse = [[tree.CONST, Fraction(5)]]
        ranked = evolution.rank([zero_big, zero_small, worse], helpers.make_task(['5 | 1']))
        self.assertEqual([record[0] for record in ranked], [Fraction(0)] * 3)
        self.assertEqual([record[1] for record in ranked], [1, 1, 3])

    def test_fit_switch_follows_params(self):
        self.assertTrue(evolution.fit_on({'fit_coefficients': 1}))
        self.assertFalse(evolution.fit_on({'fit_coefficients': 0}))


class GenerationTest(unittest.TestCase):
    def setUp(self):
        self.params = dict(SMALL)
        self.rng = random.Random(42)
        self.population = [random_individual(self.rng, 1, 1, 4) for _ in range(20)]

    def ranking_key(self, record):
        error, misses = individual.judge_individual(record[2], SQUARE, evolution.fit_on(self.params),
                                                    evolution.exact_mode(self.params))
        return evolution.order_key((error, record[1], record[2], misses), evolution.exact_mode(self.params),
                                   len(SQUARE['examples']))

    def test_next_generation_shape_elite_and_order(self):
        before = evolution.rank(self.population, SQUARE)
        after = evolution.next_generation(before, SQUARE, self.params, self.rng)
        self.assertEqual(len(after), 20)
        self.assertLessEqual(self.ranking_key(after[0]), self.ranking_key(before[0]))   # лучшая не ухудшилась
        for record in before[:2]:                                       # элита переходит без изменений
            self.assertIn(record, after)
        self.assertEqual(after, sorted(after, key=self.ranking_key))    # порядок — по правилу точных попаданий

    def test_ranking_prefers_exact_hits_then_error_then_size(self):
        # Гладкая формула 2*x + 1 и кусочная if(x < 2, x, 9) ошибаются одинаково (5/3), но кусочная угадывает 2 числа из 3.
        task = helpers.make_task(['1 | 1', '2 | 4', '3 | 9'])
        smooth = [['+', ['*', [tree.VAR, 0], [tree.CONST, Fraction(2)]], [tree.CONST, Fraction(1)]]]
        partly = [['if', ['<', [tree.VAR, 0], [tree.CONST, Fraction(2)]], [tree.VAR, 0], [tree.CONST, Fraction(9)]]]
        exact = [['*', [tree.VAR, 0], [tree.VAR, 0]]]
        self.assertEqual([individual.judge_individual(one, task, False) for one in (smooth, partly, exact)],
                         [(Fraction(5, 3), 3), (Fraction(5, 3), 1), (Fraction(0), 0)])
        with_rule = evolution.rank([smooth, partly, exact], task, fit=False, mode=1)
        without = evolution.rank([smooth, partly, exact], task, fit=False)
        self.assertEqual([record[2] for record in with_rule], [exact, partly, smooth])
        self.assertEqual([record[2] for record in without], [exact, smooth, partly])
        self.assertEqual([record[2] for record in evolution.rank([smooth, partly, exact], task, fit=False, mode=2)],
                         [exact, partly, smooth])                           # мягко: 5/3 + 1/3 < 5/3 + 1
        # С коэффициентами гладкая формула ошибается меньше (4/9 < 5/3), но жёсткое правило всё равно ставит кусочную вперёд.
        with_fit = evolution.rank([smooth, partly, exact], task, fit=True, mode=1)
        self.assertEqual([record[0] for record in with_fit], [Fraction(0), Fraction(5, 3), Fraction(4, 9)])
        self.assertEqual([record[2] for record in with_fit], [exact, partly, smooth])
        self.assertEqual([record[2] for record in evolution.rank([smooth, partly, exact], task)], [exact, smooth, partly])
        # Мягкое правило уступает: 4/9 + 1 < 5/3 + 1/3 — здесь побеждает гладкая формула.
        self.assertEqual([record[2] for record in evolution.rank([smooth, partly, exact], task, fit=True, mode=2)],
                         [exact, smooth, partly])
        self.assertEqual(evolution.order_key((Fraction(1, 3), 9, None, 2), 1, 6), (2, Fraction(1, 3), 9))
        self.assertEqual(evolution.order_key((Fraction(1, 3), 9, None, 2), 2, 6), (Fraction(2, 3), 9))
        self.assertEqual(evolution.order_key((Fraction(1, 3), 9, None, 2), 0, 6), (Fraction(1, 3), 9))
        self.assertEqual([evolution.exact_mode(dict(evolution.PARAMS, prefer_exact_hits=value)) for value in (0, 1, 2, 7)],
                         [0, 1, 2, 2])

    def test_depth_limit_holds(self):
        ranked = evolution.rank(self.population, SQUARE)
        for _ in range(15):
            ranked = evolution.next_generation(ranked, SQUARE, self.params, self.rng)
        for _, _, member in ranked:
            self.assertLessEqual(individual.individual_depth(member), 4)

    def test_same_seed_same_result(self):
        def once():
            return evolution.next_generation(evolution.rank(self.population, SQUARE), SQUARE, self.params,
                                             random.Random(9))
        self.assertEqual(once(), once())

    def test_tournament_prefers_better_individuals(self):
        ranked = evolution.rank(self.population, SQUARE)
        picks = [evolution.tournament_select(ranked, self.rng, 3) for _ in range(300)]
        self.assertIn(ranked[0][2], picks)
        self.assertGreater(picks.count(ranked[0][2]), picks.count(ranked[-1][2]))

    def test_weights_choose_modes(self):
        for weights, expected in (((1, 0, 0), 'crossover'), ((0, 1, 0), 'mutation'), ((0, 0, 1), 'random')):
            params = dict(self.params, crossover_weight=weights[0], mutation_weight=weights[1],
                          random_weight=weights[2])
            self.assertEqual({evolution.choose_mode(self.rng, params) for _ in range(20)}, {expected})

    def test_mutation_mode_changes_one_output_of_a_population_member(self):
        params = dict(self.params, crossover_weight=0, mutation_weight=1, random_weight=0)
        population = [list(member) for member in (ONE + TWO, THREE + ONE, TWO + THREE)]
        task = helpers.make_task(['0 | 1 2'])
        ranked = evolution.rank(population, task)
        for _ in range(20):
            child = evolution.make_child(ranked, self.rng, task, params)
            differences = [sum(a != b for a, b in zip(child, member)) for member in population]
            self.assertEqual(min(differences), 1)                       # ровно один выход отличатся от родителя

    def test_too_deep_child_is_replaced_by_parent(self):
        tall = ['+', [tree.VAR, 0], ['+', [tree.VAR, 0], ['+', [tree.VAR, 0], [tree.VAR, 0]]]]   # глубина 4
        params = dict(self.params, max_depth=2, crossover_weight=0, mutation_weight=1, random_weight=0)
        ranked = evolution.rank([[tall]] * 4, SQUARE)
        for _ in range(20):
            child = evolution.make_child(ranked, self.rng, SQUARE, params)
            self.assertEqual(individual.individual_depth(child), 4)     # глубже родителя не бывает


class RunTest(unittest.TestCase):
    def setUp(self):
        self.rng = random.Random(3)
        self.state = session.new_session(SQUARE, SMALL, self.rng)

    def test_generation_counter_and_events(self):
        events = []
        info = evolution_run.run_generations(
            self.state, self.rng, 45,
            lambda event, state, details: events.append((event, state['generation'])))
        self.assertEqual(self.state['generation'], 45)
        self.assertEqual(len(self.state['population']), 20)
        self.assertEqual((info['generation'], info['generations']), (45, 45))
        self.assertEqual([generation for event, generation in events if event == 'autosave'], [20, 40])
        self.assertEqual([generation for event, generation in events if event == 'progress'], [10, 20, 30, 40])
        self.assertEqual(events[-1], ('done', 45))
        self.assertGreater(info['nanoseconds'], 0)

    def test_zero_generations_only_reports_done(self):
        events = []
        evolution_run.run_generations(self.state, self.rng, 0, lambda event, state, details: events.append(event))
        self.assertEqual(events, ['done'])
        self.assertEqual(self.state['generation'], 0)

    def test_interrupt_keeps_fresh_population(self):
        def interrupt(event, state, details):
            if event == 'progress':
                raise KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            evolution_run.run_generations(self.state, self.rng, 100, interrupt)
        self.assertEqual(self.state['generation'], 10)                  # прервано на первом сообщении о прогрессе
        self.assertEqual(len(self.state['population']), 20)

    def test_reaches_zero_error_and_keeps_evolving(self):
        # Зерно 3 и предел глубины 3 подобраны по замеру: формула x*x + 1/2 находится за 17 поколений.
        shallow = dict(evolution.PARAMS, max_depth=3)
        state = session.new_session(SQUARE, shallow, self.rng)
        reports = []
        evolution_run.run_generations(
            state, self.rng, 150,
            lambda event, details_state, details: reports.append(details['best'][:2]))
        errors = [error for error, _ in reports]
        self.assertEqual(errors[-1], Fraction(0))                       # точная формула найдена
        self.assertEqual(errors, sorted(errors, reverse=True))          # ошибка лучшей особи только убывает
        sizes_after_zero = [size for error, size in reports if error == 0]
        self.assertGreater(len(sizes_after_zero), 3)                    # после нуля эволюция продолжается
        self.assertEqual(sizes_after_zero, sorted(sizes_after_zero, reverse=True))   # и упрощает особь


if __name__ == '__main__':
    unittest.main()
