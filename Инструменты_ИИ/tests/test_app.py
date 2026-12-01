"""Сквозные тесты программы через главное меню: все пять пунктов, продолжение прогресса, устойчивость к ошибкам ввода."""

import json
import sys
import unittest
from pathlib import Path

import bootstrap   # должен идти раньше импорта core: настраивает sys.path
from core import app, paths

import helpers

MENU = ('Начать эволюцию', 'Тестировать лучшую особь', 'Сохранить лучшую особь в файл',
        'Сохранить текущую популяцию в файл', 'Загрузить популяцию из файла')
ROWS = ['1 2 | 5', '0 0 | 3', '2 3 | 9', '-1 4 | -1']


class AppTest(unittest.TestCase):
    def setUp(self):
        self.root = helpers.scratch_dir()
        helpers.write_task_file(self.root, ROWS)

    def run_app(self, answers, seed=1, task_override=None):
        console = helpers.FakeConsole(answers)
        console.run_app(self.root, seed=seed, task_override=task_override)
        self.assertEqual(helpers.unexpected_characters(console.text()), '', 'в выводе есть опасные символы')
        return console.text()

    def state(self):
        return json.loads((self.root / 'сохранения' / 'состояние.json').read_text(encoding='utf-8'))

    def test_menu_lists_five_items_and_exits(self):
        text = self.run_app(['0'])
        self.assertIn('Файл задачи: ' + str(self.root / 'данные' / 'задача.txt'), text)
        for number, title in enumerate(MENU, 1):
            self.assertIn(str(number) + ') ' + title, text)

    def test_full_flow_of_all_items(self):
        text = self.run_app(['1', '30', '2', '6 7', 'выход', '3', '', '4', 'поп.json', '5', 'поп.json', '0'])
        self.assertIn('Новая эволюция: случайная популяция из 60 особей.', text)
        self.assertIn('Старт с поколения 0. Задача: 2 входа, 1 выход, 4 примера.', text)
        self.assertIn('Прогон закончен: 30 поколений за', text)
        self.assertIn('\nВыходы: y0 = 45', text)                     # 6 * 7 + 3, точно
        self.assertIn('Сохранено: ' + str(self.root / 'лучшая_особь.txt'), text)
        self.assertIn('Сохранена популяция: 60 особей, 30 поколений. Файл: ' + str(self.root / 'поп.json'), text)
        self.assertIn('Загружена популяция: 60 особей, 30 поколений.', text)
        self.assertEqual(self.state()['generation'], 30)
        best = (self.root / 'лучшая_особь.txt').read_text(encoding='utf-8')
        self.assertTrue(best.startswith('Лучшая особь\nПоколение: 30\n'))
        self.assertIn('Выход 0 = ', best)
        saved = json.loads((self.root / 'поп.json').read_text(encoding='utf-8'))
        self.assertEqual((saved['generation'], len(saved['population'])), (30, 60))

    def test_progress_is_taken_from_where_it_stopped(self):
        first = self.run_app(['1', '25', '0'])
        self.assertIn('Старт с поколения 0.', first)
        second = self.run_app(['1', '5', '0'])
        self.assertIn('Продолжаю сохранённый прогресс: поколение 25.', second)
        self.assertIn('Старт с поколения 25.', second)
        self.assertEqual(self.state()['generation'], 30)

    def test_same_seed_and_input_give_same_result(self):
        self.run_app(['1', '20', '3', '', '0'])
        here = (self.root / 'лучшая_особь.txt').read_text(encoding='utf-8')
        self.setUp()
        self.run_app(['1', '20', '3', '', '0'])
        self.assertEqual((self.root / 'лучшая_особь.txt').read_text(encoding='utf-8'), here)

    def test_other_items_need_evolution_first(self):
        for item in ('2', '3', '4'):
            self.setUp()
            self.assertIn('сначала запустите эволюцию', self.run_app([item, '0']))

    def test_wrong_inputs_do_not_crash(self):
        text = self.run_app(['9', 'abc', '1', 'ноль', '1', '5', '2', '1 2 3', 'a b', 'ВЫХОД', '3', 'папка/файл.txt', '0'])
        self.assertIn('Такого пункта нет. Введите число от 1 до 5.', text)
        self.assertEqual(text.count('Нужно целое число, начиная с 1.'), 1)
        self.assertIn('Нужно 2 числа через пробел', text)
        self.assertIn('Сохранено: ' + str(self.root / 'папка' / 'файл.txt'), text)

    def test_bad_task_file_is_reported_not_crashed(self):
        helpers.write_task_file(self.root, ['1 2'])
        text = self.run_app(['1', '5', '0'])
        self.assertIn("Ошибка в файле задачи: строка 1: нет разделителя '|'", text)
        self.assertFalse((self.root / 'сохранения').exists())

    def test_task_with_no_inputs(self):
        helpers.write_task_file(self.root, ['| 42'])
        text = self.run_app(['1', '12', '2', '', 'выход', '0'])
        self.assertIn('Задача: 0 входов, 1 выход, 1 пример.', text)
        self.assertIn('У этой задачи нет входов.', text)
        self.assertIn('\nВыходы: y0 = ', text)

    def test_task_file_from_command_line(self):
        other = self.root / 'другая.txt'
        other.write_text('1 1 | 2\n2 2 | 4\n', encoding='utf-8')
        text = self.run_app(['1', '3', '0'], task_override=str(other))
        self.assertIn('Файл задачи: ' + str(other), text)
        self.assertIn('Задача: 2 входа, 1 выход, 2 примера.', text)

    def test_missing_task_file_is_explained(self):
        (self.root / 'данные' / 'задача.txt').unlink()
        text = self.run_app(['1', '5', '0'])
        self.assertIn('Файл задачи не найден. Создайте его:', text)
        self.assertIn('Ошибка в файле задачи: файл задачи не найден', text)

    def test_interrupted_evolution_saves_progress(self):
        console = helpers.FakeConsole(['1', '500', '0'])
        write = console.write

        def interrupt_on_progress(text=''):
            if str(text).startswith('Поколение'):        # Ctrl+C пришёл во время прогона
                raise KeyboardInterrupt
            write(text)

        app.main(root=self.root, seed=1, read=console.read, write=interrupt_on_progress)
        self.assertIn('Прервано.', console.text())
        self.assertEqual(self.state()['generation'], 10)   # прервано на первом сообщении о прогрессе

    def test_load_rejects_foreign_file(self):
        (self.root / 'чужой.json').write_text('{"hello": 1}', encoding='utf-8')
        text = self.run_app(['5', 'чужой.json', '5', 'нет.txt', '0'])
        self.assertIn('Это не файл сохранения программы.', text)
        self.assertIn('Не удалось загрузить: не удалось прочитать файл', text)

    def test_load_rejects_other_shape(self):
        self.run_app(['1', '5', '4', '', '0'])
        helpers.write_task_file(self.root, ['1 2 3 | 5', '0 0 0 | 3'])
        text = self.run_app(['5', '', '0'])
        self.assertIn('Популяция не подходит: в файле особи с 2 входами и 1 выходами', text)
        self.assertIn('а у текущей задачи 3 и 1', text)


class StartTest(unittest.TestCase):
    """Точка входа app.start: пауза, EOF и непредвиденная ошибка не должны оставлять пользователя без объяснения."""

    def run_start(self, arguments, stdin='', main=None):
        import contextlib
        import io
        from unittest import mock
        output, errors = io.StringIO(), io.StringIO()
        with mock.patch.object(sys, 'stdin', io.StringIO(stdin)), \
                mock.patch.object(app, 'main', side_effect=main), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            app.start(arguments)
        return output.getvalue() + errors.getvalue()

    def test_no_pause_flag(self):
        self.assertEqual(self.run_start(['--no-pause']), '')

    def test_pause_waits_for_enter(self):
        self.assertEqual(self.run_start([], stdin='\n'), 'Нажмите Enter, чтобы закрыть программу...')

    def test_unexpected_error_is_explained(self):
        output = self.run_start(['--no-pause'], main=RuntimeError('бум'))
        self.assertIn('Программа остановлена из-за непредвиденной ошибки.', output)
        self.assertIn('бум', output)

    def test_end_of_input_is_a_quiet_exit(self):
        output = self.run_start(['--no-pause'], main=EOFError())
        self.assertIn('Выход.', output)


if __name__ == '__main__':
    unittest.main()
