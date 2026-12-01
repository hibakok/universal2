"""Хранение и состояние: файлы JSON, круг сохранение-загрузка, испорченные сохранения, продолжение прогона, прогресс."""

import copy
import json
import random
import unittest
from fractions import Fraction

import bootstrap   # должен идти раньше импорта core: настраивает sys.path
from core import app, evolution, evolution_run, individual, progress, session, storage
from core.exact import DataError

import helpers

ROWS = ['1 | 1', '2 | 4', '3 | 9', '0 | 0']
PARAMS = dict(evolution.PARAMS, population_size=12)


def make_state(seed=5):
    rng = random.Random(seed)
    return session.new_session(helpers.make_task(ROWS), PARAMS, rng), rng


class StorageTest(unittest.TestCase):
    def setUp(self):
        self.folder = helpers.scratch_dir()
        self.path = self.folder / 'внутри' / 'файл.json'

    def test_write_creates_folders_and_no_temp_is_left(self):
        storage.save_json(self.path, {'a': 1})
        self.assertEqual(storage.load_json(self.path), {'a': 1})
        self.assertEqual([p.name for p in self.path.parent.iterdir()], ['файл.json'])

    def test_missing_and_broken_files(self):
        with self.assertRaisesRegex(DataError, 'не удалось прочитать'):
            storage.load_json(self.path)
        self.path.parent.mkdir(parents=True)
        self.path.write_text('{это не json', encoding='utf-8')
        with self.assertRaisesRegex(DataError, 'испорчен'):
            storage.load_json(self.path)

    def test_replace_file_overwrites_target(self):
        source, target = self.folder / 'a.txt', self.folder / 'b.txt'
        source.write_text('новое', encoding='utf-8')
        target.write_text('старое', encoding='utf-8')
        storage.replace_file(source, target)
        self.assertEqual(target.read_text(encoding='utf-8'), 'новое')
        self.assertFalse(source.exists())


class SessionDataTest(unittest.TestCase):
    def test_round_trip_through_json_text(self):
        state, rng = make_state()
        evolution_run.run_generations(state, rng, 7)
        data = json.loads(json.dumps(session.session_to_data(state, rng), ensure_ascii=False))
        self.assertEqual(data['format'], storage.FORMAT_VERSION)
        self.assertEqual(data['task']['n_inputs'], 1)
        loaded, rng2 = session.session_from_data(data, state['task'])
        self.assertEqual(loaded['population'], state['population'])
        self.assertEqual(loaded['generation'], 7)
        self.assertEqual(loaded['params'], state['params'])
        self.assertEqual([rng.randrange(10 ** 6) for _ in range(5)], [rng2.randrange(10 ** 6) for _ in range(5)])

    def test_saved_shape(self):
        state, rng = make_state()
        data = session.session_to_data(state, rng)
        self.assertEqual(session.saved_shape(data), (1, 1))
        self.assertIsNone(session.saved_shape({'format': 99, 'task': data['task']}))
        self.assertIsNone(session.saved_shape([1, 2]))
        self.assertIsNone(session.saved_shape({'format': storage.FORMAT_VERSION}))

    def test_broken_saves_are_rejected_with_explanation(self):
        state, rng = make_state()
        good = session.session_to_data(state, rng)

        def broken(change):
            data = copy.deepcopy(good)
            change(data)
            return data

        cases = [
            (lambda d: d.update(generation=-1), 'номер поколения'),
            (lambda d: d.pop('population'), 'нет популяции'),
            (lambda d: d['population'].__setitem__(0, [[['x', 0]]]), 'особь 1'),
            (lambda d: d['population'].__setitem__(0, [['x', 9]]), 'особь 1: номер входа'),
            (lambda d: d['population'].__setitem__(0, [['+', ['x', 0]]]), 'особь 1:.*число аргументов'),
            (lambda d: d['population'].__setitem__(0, ['x', 0]), 'особь 1'),
            (lambda d: d.update(rng=[3, 'a', None]), 'генератора'),
            (lambda d: d.update(rng=None), 'генератора'),
        ]
        for change, message in cases:
            with self.assertRaisesRegex(DataError, message):
                session.session_from_data(broken(change), state['task'])

    def test_saved_params_override_defaults(self):
        state, rng = make_state()
        data = session.session_to_data(state, rng)
        data['params'] = {'max_depth': 3}
        loaded, _ = session.session_from_data(data, state['task'])
        self.assertEqual(loaded['params'], dict(evolution.PARAMS, max_depth=3))

    def test_dangerous_saved_params_fall_back_to_defaults(self):
        # Файл мог быть испорчен или поправлен руками: значения, ломающие эволюцию, не принимаются.
        state, rng = make_state()
        data = session.session_to_data(state, rng)
        data['params'] = {'max_depth': 0, 'tournament_size': -3, 'population_size': 40.5, 'elite_size': True,
                          'crossover_weight': 0, 'mutation_weight': 0, 'random_weight': 0, 'лишнее': 1}
        loaded, _ = session.session_from_data(data, state['task'])
        self.assertEqual(loaded['params'], evolution.PARAMS)
        data['params'] = None
        loaded, _ = session.session_from_data(data, state['task'])
        self.assertEqual(loaded['params'], evolution.PARAMS)
        kept = dict(evolution.PARAMS, population_size=17, max_depth=4)
        self.assertEqual(evolution.clean_params(kept), kept)

    def test_saved_shape_mismatch_is_left_to_caller(self):
        state, rng = make_state()
        data = session.session_to_data(state, rng)
        other = helpers.make_task(['1 2 | 3', '4 5 | 6'])
        self.assertNotEqual(session.saved_shape(data), (other['n_inputs'], other['n_outputs']))


class ResumeTest(unittest.TestCase):
    def test_paused_run_equals_continuous_run(self):
        continuous, rng = make_state()
        evolution_run.run_generations(continuous, rng, 30)

        paused, rng = make_state()
        evolution_run.run_generations(paused, rng, 10)
        data = json.loads(json.dumps(session.session_to_data(paused, rng)))
        paused, rng = session.session_from_data(data, paused['task'])
        evolution_run.run_generations(paused, rng, 20)

        self.assertEqual(paused['generation'], continuous['generation'])
        self.assertEqual(paused['population'], continuous['population'])


class ProgressTest(unittest.TestCase):
    def setUp(self):
        self.root = helpers.scratch_dir()

    def context(self, rows=ROWS, answers=()):
        console = helpers.FakeConsole(answers)
        context = app.build_context(self.root, seed=1, read=console.read, write=console.write)
        context['task'] = helpers.make_task(rows)
        context['console'] = console
        return context

    def test_no_saved_progress(self):
        context = self.context()
        self.assertIsNone(progress.load_progress(context))
        self.assertIsNone(progress.require_session(context))
        self.assertIn('сначала запустите эволюцию', context['console'].text())

    def test_new_progress_is_saved_and_taken_again(self):
        context = self.context()
        state = progress.ensure_session(context)
        evolution_run.run_generations(state, context['rng'], 12)
        self.assertTrue(progress.save_progress(context))
        self.assertTrue(context['state_file'].is_file())

        again = self.context()
        loaded = progress.require_session(again)
        self.assertEqual(loaded['generation'], 12)
        self.assertEqual(loaded['population'], state['population'])
        self.assertIn('Продолжаю сохранённый прогресс: поколение 12', again['console'].text())

    def test_other_task_shape_moves_progress_aside(self):
        context = self.context()
        state = progress.ensure_session(context)
        progress.save_progress(context)

        other = self.context(rows=['1 2 | 3'])
        self.assertIsNone(progress.load_progress(other))
        self.assertFalse(context['state_file'].exists())
        self.assertTrue((self.root / 'сохранения' / 'состояние_не_подходит.json').is_file())
        self.assertIn('отложен в файл', other['console'].text())

    def test_changed_examples_keep_population_and_warn(self):
        context = self.context()
        progress.ensure_session(context)
        progress.save_progress(context)
        changed = self.context(rows=['1 | 2', '2 | 5'])
        self.assertIsNotNone(progress.load_progress(changed))
        self.assertIn('примеры в файле задачи изменились', changed['console'].text())

    def test_broken_file_starts_anew_with_message(self):
        context = self.context()
        context['state_file'].parent.mkdir(parents=True)
        context['state_file'].write_text('{', encoding='utf-8')
        state = progress.ensure_session(context)
        self.assertEqual(state['generation'], 0)
        self.assertIn('не читается', context['console'].text())

    def test_show_best_and_report_event(self):
        context = self.context()
        state = progress.ensure_session(context)
        evolution_run.run_generations(state, context['rng'], 3)
        progress.show_best(context)
        # Запись с известной судьбой: формула if(x0 < 2, x0, 9) угадывает точно 3 числа из 4, ошибка 5/4;
        # с коэффициентами она потеряла бы точность, поэтому судится и печатается как есть.
        member = [['if', ['<', ['x', 0], ['c', Fraction(2)]], ['x', 0], ['c', Fraction(9)]]]
        record = (Fraction(5, 4), 6, member)
        self.assertEqual(individual.judge_individual(member, state['task'], True, 1), (Fraction(5, 4), 1))
        self.assertEqual(progress.exact_hits(state, record), (3, 4))
        info = evolution_run.run_info(state, 3, 5 * 10 ** 9, record)
        progress.report_event(context, 'progress', state, info)
        progress.report_event(context, 'done', state, info)
        text = context['console'].text()
        self.assertIn('Лучшая особь (поколение 3): точно ', text)
        self.assertIn('Поколение 3 | точно: 3 из 4 | лучшая ошибка: 5/4 (это приблизительно 1.250000000000) | узлов: 6'
                      ' | 1.667 с/поколение', text)
        self.assertIn('Прогон закончен: 3 поколения за 5 с', text)
        info['best'] = (Fraction(1, 3), 3, state['population'][0])
        progress.report_event(context, 'done', state, info)
        self.assertIn('лучшая ошибка: 1/3 (это приблизительно 0.333333333333)', context['console'].text())


if __name__ == '__main__':
    unittest.main()
