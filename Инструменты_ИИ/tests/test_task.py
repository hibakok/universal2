"""Задача: чтение файла «входы | выходы», сообщения об ошибках, отпечаток задачи."""

import unittest
from fractions import Fraction

import bootstrap   # должен идти раньше импорта core: настраивает sys.path
from core import task
from core.exact import DataError

import helpers


class ParseLineTest(unittest.TestCase):
    def test_pair(self):
        self.assertEqual(task.parse_line('1 -0.5 1/3 | 2 4', 1),
                         ([Fraction(1), Fraction(-1, 2), Fraction(1, 3)], [Fraction(2), Fraction(4)]))

    def test_extra_spaces_around_separator(self):
        self.assertEqual(task.parse_line('  1   |   2  ', 4), ([Fraction(1)], [Fraction(2)]))

    def test_comment_and_blank_lines_are_skipped(self):
        self.assertIsNone(task.parse_line('# комментарий', 1))
        self.assertIsNone(task.parse_line('   ', 2))
        self.assertIsNone(task.parse_line('', 3))

    def test_no_separator(self):
        with self.assertRaisesRegex(DataError, 'строка 7.*разделителя'):
            task.parse_line('1 2 3', 7)

    def test_not_a_number(self):
        with self.assertRaisesRegex(DataError, 'строка 2.*abc'):
            task.parse_line('1 abc | 2', 2)

    def test_empty_inputs_allowed(self):
        self.assertEqual(task.parse_line('| 5', 1), ([], [Fraction(5)]))


class LoadTaskTest(unittest.TestCase):
    def test_file_with_comments_crlf_and_bom(self):
        root = helpers.scratch_dir()
        path = root / 'задача.txt'
        path.write_bytes('\ufeff# комментарий\r\n1 2 | 3\r\n\r\n0 0 | 0\r\n'.encode('utf-8'))
        loaded = task.load_task(path)
        self.assertEqual((loaded['n_inputs'], loaded['n_outputs']), (2, 1))
        self.assertEqual(loaded['examples'], [([Fraction(1), Fraction(2)], [Fraction(3)]),
                                              ([Fraction(0), Fraction(0)], [Fraction(0)])])
        self.assertEqual(len(loaded['fingerprint']), 16)

    def test_shipped_example_file_is_valid(self):
        import bootstrap as boot
        loaded = task.load_task(boot.ROOT / 'данные' / 'задача.txt')
        self.assertEqual((loaded['n_inputs'], loaded['n_outputs']), (2, 1))
        self.assertEqual(len(loaded['examples']), 7)

    def test_several_outputs(self):
        root = helpers.scratch_dir()
        loaded = task.load_task(helpers.write_task_file(root, ['1 | 2 3', '4 | 5 6']))
        self.assertEqual((loaded['n_inputs'], loaded['n_outputs']), (1, 2))

    def test_errors(self):
        root = helpers.scratch_dir()
        cases = {
            root / 'нет.txt': 'не найден',
            helpers.write_task_file(root, ['# только комментарий']): 'нет ни одной пары',
            helpers.write_task_file(root, ['1 | 2', '3 4 | 5']): 'строка 2.*2 входов и 1 выходов.*1 и 1',
            helpers.write_task_file(root, ['1 | 2', '3 | 4 5']): 'строка 2.*1 входов и 2 выходов',
            helpers.write_task_file(root, ['1 2 |']): 'должны быть выходы',
            helpers.write_task_file(root, ['1 | два']): 'строка 1.*это не число',
        }
        for path, message in cases.items():
            with self.assertRaisesRegex(DataError, message, msg=str(path)):
                task.load_task(path)


class FingerprintTest(unittest.TestCase):
    def test_same_numbers_same_print(self):
        first = helpers.make_task(['0.5 | 1', '2 | 3'])
        second = helpers.make_task(['1/2 | 1', ' 2 | 3 '])
        self.assertEqual(first['fingerprint'], second['fingerprint'])

    def test_changed_numbers_change_print(self):
        first = helpers.make_task(['0.5 | 1', '2 | 3'])
        second = helpers.make_task(['0.5 | 1', '2 | 4'])
        self.assertNotEqual(first['fingerprint'], second['fingerprint'])


if __name__ == '__main__':
    unittest.main()
