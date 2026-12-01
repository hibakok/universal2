"""Инструменты ИИ: лестница задач (доля решённых, медиана, отчёт, ожидания) и учёт файлов, которые пишет программа."""

import contextlib
import io
import unittest
from fractions import Fraction
from pathlib import Path

import bootstrap   # должен идти раньше импорта core: настраивает sys.path
import ab
import checks
import codeinfo
import ladder
from core import evolution, task

import helpers

ROOT = Path(__file__).resolve().parents[2]


def row(name, solved, seeds, expectation=ladder.SOLVED, error=0):
    return {'file': 'данные/задачи/' + name + '.txt', 'name': name, 'expectation': expectation,
            'solved': solved, 'seeds': seeds, 'limit': 600, 'middle': 12, 'worst': 30, 'error': Fraction(error),
            'nanoseconds': 6 * 10 ** 9, 'generations': 1000}


class LadderArithmeticTest(unittest.TestCase):
    def test_required_share_of_solved_attempts(self):
        self.assertEqual([ladder.required(count) for count in range(1, 11)], [1, 2, 3, 4, 4, 5, 6, 7, 8, 8])

    def test_middle_is_whole_and_takes_the_upper_value(self):
        values = ([], [9], [9, 1, 4], [1, 2, 8, 9])
        self.assertEqual([ladder.middle(found) for found in values], [0, 9, 4, 8])

    def test_regressions_only_for_tasks_expected_to_be_solved(self):
        rows = [row('а', 3, 5), row('б', 4, 5), row('в', 0, 5, ladder.UNSOLVED, 7)]
        self.assertEqual(ladder.regressions(rows), ['а — решено 3 из 5, нужно не меньше 4'])
        self.assertTrue(ladder.is_regression(rows[0]))
        self.assertFalse(ladder.is_regression(rows[2]))

    def test_report_aligns_columns_and_summarizes(self):
        rows = [row('а', 3, 5), row('б', 5, 5), row('в', 0, 5, ladder.UNSOLVED, 7)]
        lines = ladder.report(rows)
        self.assertEqual(helpers.unexpected_characters('\n'.join(lines)), '')
        width = sum(ladder.COLUMNS)                         # колонка ожидания начинается на одном и том же месте
        self.assertEqual(lines[0][width:], 'Ожидание')
        self.assertEqual([line[width:] for line in lines[1:4]], [ladder.SOLVED, ladder.SOLVED, ladder.UNSOLVED])
        self.assertEqual(lines[3][:width], 'в'.ljust(28) + '0/5'.ljust(9) + '-'.ljust(9) + '-'.ljust(9) +
                         '6'.ljust(14) + '7'.ljust(26))
        self.assertEqual(lines[2][sum(ladder.COLUMNS[:-1]):width], ' ' * 26)   # решено всеми — ошибка не нужна
        self.assertIn('задач 2, из них решаются 1; задач «пока не решается»: 1.', lines[5])
        self.assertIn('Откат: а — решено 3 из 5, нужно не меньше 4 (предел 600 поколений на попытку)', lines[6])
        self.assertIn('Впереди (пока не решается): в.', lines[7])

    def test_one_short_attempt_on_a_real_task(self):
        attempt = ladder.solve_time(helpers.make_task(['1 | 2', '2 | 4', '3 | 6', '4 | 8']), 1, 2)
        self.assertEqual(attempt['generations'] <= 2, True)
        self.assertEqual(attempt['found'], attempt['error'] == 0)
        self.assertIsInstance(attempt['error'], Fraction)
        self.assertGreater(attempt['nanoseconds'], 0)

    def test_command_line_prints_report_and_returns_code(self):
        # Противоречивая задача (один вход — два разных выхода) не решается никогда: код возврата зависит только от ожидания.
        root = helpers.scratch_dir()
        path = root / 'невозможная.txt'
        output = io.StringIO()
        for expectation, code in ((ladder.SOLVED, 1), (ladder.UNSOLVED, 0)):
            path.write_text('# ожидание: ' + expectation + '\n1 | 1\n1 | 2\n', encoding='utf-8')
            with contextlib.redirect_stdout(output):
                self.assertEqual(ladder.main(['--file', str(path), '--seeds', '1', '--limit', '2']), code)
        text = output.getvalue()
        self.assertEqual(text.count('0/1'), 2)                          # обе попытки напечатаны в таблице
        self.assertIn('Откат: невозможная — решено 0 из 1, нужно не меньше 1', text)
        self.assertIn('Впереди (пока не решается): невозможная.', text)


class AbToolTest(unittest.TestCase):
    def test_variant_files_are_the_whole_ladder_or_one_file(self):
        # Без --file сравнивается вся лестница (список файлов), а не список из одного списка.
        self.assertEqual(ab.variant_files(''), ladder.task_files(ladder.ROOT))
        self.assertEqual(len(ab.variant_files('')), 11)
        self.assertEqual(ab.variant_files('C:/задачи/моя.txt'), [Path('C:/задачи/моя.txt')])

    def test_variant_text_becomes_params(self):
        self.assertEqual(ab.parse_variant('обычное'), evolution.PARAMS)
        self.assertEqual(ab.parse_variant(' fit_coefficients=0, prefer_exact_hits=0 ')['fit_coefficients'], 0)
        self.assertEqual(ab.parse_variant('fit_coefficients=0')['prefer_exact_hits'], 2)     # остальное — по умолчанию
        for text in ('fit=0', 'elite_size', 'elite_size=0', 'fit_coefficients=x', ''):
            with self.assertRaises(ValueError, msg=text):
                ab.parse_variant(text)
        self.assertEqual(ab.variant_name(1, ' fit_coefficients=0 '), 'B: fit_coefficients=0')

    def test_report_compares_variants_on_the_same_rows(self):
        results = [('A: обычное', [row('а', 3, 5), row('б', 5, 5)]),
                   ('B: fit_coefficients=0', [row('а', 5, 5), row('б', 5, 5)])]
        lines = ab.report(results)
        self.assertEqual(helpers.unexpected_characters('\n'.join(lines)), '')
        self.assertTrue(lines[0].startswith('Задача'.ljust(26) + 'A решено'.ljust(9) + 'A медиана'.ljust(9) +
                                            'A худшее'.ljust(9) + 'B решено'.ljust(9) + 'B медиана'.ljust(9) + 'B худшее'))
        self.assertIn('(A: обычное | B: fit_coefficients=0)', lines[0])
        self.assertEqual(lines[1], 'а'.ljust(26) + '3/5'.ljust(9) + '12'.ljust(9) + '30'.ljust(9) +
                         '5/5'.ljust(9) + '12'.ljust(9) + '30')
        self.assertEqual(lines[4], 'A: обычное — решено 8 из 10 попыток, 6 мс/поколение')
        self.assertEqual(lines[-2], 'Лучше задач: A: обычное — 0, B: fit_coefficients=0 — 1, поровну — 1.')
        self.assertEqual([ab.better(one, two) for one, two in zip(results[0][1], results[1][1])], [1, 0])

    def test_command_line_runs_both_variants_and_restores_params(self):
        # Противоречивая задача не решается ни одним вариантом: сравнение пустое, но оба варианта реально прогнаны.
        path = helpers.scratch_dir() / 'невозможная.txt'
        path.write_text('1 | 1\n1 | 2\n', encoding='utf-8')
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = ab.main(['обычное', 'fit_coefficients=0', '--file', str(path), '--seeds', '1', '--limit', '2'])
        self.assertEqual(code, 0)
        self.assertEqual(output.getvalue().count('0/1'), 2)
        self.assertEqual(evolution.PARAMS['fit_coefficients'], 1)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(ab.main(['fit=0']), 1)


class LadderFilesTest(unittest.TestCase):
    def test_every_ladder_file_is_a_valid_task_with_an_expectation(self):
        self.assertEqual(checks.problems_ladder(ROOT), [])
        files = ladder.task_files(ROOT)
        self.assertGreaterEqual(len(files), 5)
        for path in files:
            made = task.load_task(path)
            self.assertGreater(len(made['examples']), 2, path.name)

    def test_expectation_is_a_comment_line(self):
        root = helpers.scratch_dir()
        folder = root / codeinfo.LADDER
        folder.mkdir(parents=True)
        path = folder / 'a.txt'
        path.write_text('# Ожидание записано строчкой ниже.\n# ожидание: Пока Не Решается \n1 | 2\n', encoding='utf-8')
        self.assertEqual(checks.expectation_of(path), 'пока не решается')
        self.assertEqual(checks.problems_ladder(root), [])
        path.write_text('# ожидание: наверное\n1 | 2\n', encoding='utf-8')
        self.assertEqual(checks.expectation_of(path), 'наверное')
        self.assertEqual(checks.problems_ladder(root), ['данные/задачи/a.txt: нужна строка «# ожидание: решается» '
                                                      'или «# ожидание: пока не решается»'])
        path.write_text('1 | 2\n', encoding='utf-8')
        self.assertEqual(checks.expectation_of(path), '')
        self.assertTrue(checks.problems_ladder(root))
        path.unlink()
        self.assertEqual(checks.problems_ladder(root), ['данные/задачи: нет ни одного файла задачи'])

    def test_numbers_that_came_from_float_are_reported(self):
        # Число, прошедшее через float, получает огромный знаменатель; такая задача не может быть решена точно.
        root = helpers.scratch_dir()
        path = root / codeinfo.LADDER / 'a.txt'
        path.parent.mkdir(parents=True)
        good = '# ожидание: решается\n1 | 1/3\n2 | 2/3\n'
        path.write_text(good, encoding='utf-8')
        self.assertEqual(checks.float_traces(path), [])
        path.write_text(good + '3 | 6004799503160661/18014398509481984\n', encoding='utf-8')
        self.assertEqual(checks.float_traces(path),
                         ['строка 4: число 6004799503160661/18014398509481984 — след числа с плавающей точкой'])
        self.assertEqual(checks.problems_ladder(root),
                         ['данные/задачи/a.txt: строка 4: число 6004799503160661/18014398509481984 — '
                          'след числа с плавающей точкой'])


class RepoFilesTest(unittest.TestCase):
    def test_program_outputs_are_not_repository_files(self):
        # Файлы, которые программа пишет по умолчанию, не требуют строки в карте репозитория.
        root = helpers.scratch_dir()
        (root / 'core').mkdir()
        (root / 'core' / 'a.py').write_text('', encoding='utf-8')
        for name in ('лучшая_особь.txt', 'популяция.json', 'заметки.txt'):
            (root / name).write_text('', encoding='utf-8')
        self.assertEqual([path.as_posix() for path in codeinfo.repo_files(root)], ['core/a.py', 'заметки.txt'])


if __name__ == '__main__':
    unittest.main()
