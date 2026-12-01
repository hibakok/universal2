"""Глубокий тест лестницы задач (для CI): задачи с ожиданием «решается» действительно решаются на нескольких зёрнах.

Правило то же, что у инструмента ladder.py, но попыток меньше, чтобы CI не затягивался:
5 зёрен на задачу, из них решить должны не меньше 4 за 600 поколений.
"""

import unittest
from fractions import Fraction
from pathlib import Path

import bootstrap   # должен идти раньше импорта core: настраивает sys.path
import checks
import ladder
from core import task

ROOT = Path(__file__).resolve().parents[2]
SEEDS = 5
LIMIT = 600


def files_with(expectation):
    """Файлы лестницы с данным ожиданием.

    Вход:  expectation — «решается» или «пока не решается».
    Выход: список Path.
    """
    return [path for path in ladder.task_files(ROOT) if checks.expectation_of(path) == expectation]


class LadderTest(unittest.TestCase):
    def test_solved_tasks_are_really_solved(self):
        files = files_with(ladder.SOLVED)
        self.assertTrue(files, 'в лестнице нет ни одной задачи с ожиданием «решается»')
        rows = ladder.measure(ROOT, files, SEEDS, LIMIT)
        for line in ladder.report(rows):
            print(line)
        self.assertEqual(ladder.regressions(rows), [])

    def test_unsolved_tasks_run_without_crash(self):
        # Эти задачи пока не по зубам; проверяем лишь, что программа честно работает и не падает.
        for path in files_with(ladder.UNSOLVED):
            attempt = ladder.solve_time(task.load_task(path), 1, 10)
            self.assertIsInstance(attempt['error'], Fraction, path.name)
            self.assertGreater(attempt['error'], 0, path.name)
            self.assertGreater(attempt['nanoseconds'], 0, path.name)
            self.assertEqual(attempt['generations'], 10, path.name)


if __name__ == '__main__':
    unittest.main()
