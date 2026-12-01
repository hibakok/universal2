"""Вспомогательные средства тестов: сборка задачи без файла, временная папка, подмена экрана и клавиатуры."""

import tempfile
from fractions import Fraction
from pathlib import Path

import bootstrap   # должен идти раньше импорта core: настраивает sys.path
import checks
from core import task

unexpected_characters = checks.unexpected_characters   # единое правило для тестов и проверок структуры


def numbers(text):
    """Список точных чисел из строки: "1 -0.5" -> [1, -1/2].

    Вход:  text — числа через пробел (пустая строка даёт пустой список).
    Выход: список Fraction.
    """
    return [Fraction(part) for part in text.split()]


def make_task(rows):
    """Задача из строк «входы | выходы» без чтения файла.

    Вход:  rows — список строк, например ["1 2 | 3", "0 0 | 0"].
    Выход: задача (тот же словарь, что возвращает task.load_task).
    """
    examples = []
    for row in rows:
        left, right = row.split('|')
        examples.append((numbers(left), numbers(right)))
    made = {'n_inputs': len(examples[0][0]), 'n_outputs': len(examples[0][1]), 'examples': examples}
    made['fingerprint'] = task.task_fingerprint(made)
    return made


def scratch_dir():
    """Новая пустая временная папка (удаляется самой системой позже).

    Вход:  —
    Выход: Path.
    """
    return Path(tempfile.mkdtemp(prefix='universal2_test_'))


def write_task_file(root, rows):
    """Пишет файл задачи в папке root (как это сделал бы пользователь) и возвращает путь к нему.

    Вход:  root — папка программы; rows — список строк «входы | выходы» или комментариев.
    Выход: Path к файлу.
    """
    folder = root / 'данные'
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / 'задача.txt'
    path.write_text('\n'.join(rows) + '\n', encoding='utf-8')
    return path


class FakeConsole:
    """Подмена экрана и клавиатуры: ответы берутся из списка по порядку, напечатанное собирается в список."""

    def __init__(self, answers):
        self.answers = list(answers)
        self.printed = []

    def read(self, prompt=''):
        """Очередной ответ пользователя; когда ответы кончились — EOFError (как закрытый ввод)."""
        self.printed.append('>' + str(prompt))
        if not self.answers:
            raise EOFError('ответы закончились')
        return self.answers.pop(0)

    def write(self, text=''):
        self.printed.append(str(text))

    def text(self):
        """Всё напечатанное одной строкой."""
        return '\n'.join(self.printed)

    def run_app(self, root, seed=1, task_override=None):
        """Запускает программу во временной папке с этим вводом и выводом."""
        from core import app
        app.main(root=root, task_override=task_override, seed=seed, read=self.read, write=self.write)
        return self.text()
