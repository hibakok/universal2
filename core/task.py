"""Задача: чтение пар «входы | выходы» из текстового файла и проверка файла.

Формат файла: каждая непустая строка — «входы | выходы», числа через пробел.
Строки, начинающиеся с решётки, — комментарии.
"""

import hashlib

from core.exact import DataError, parse_number

SEPARATOR = '|'


def line_error(number, message):
    """Сообщение об ошибке в строке файла задачи.

    Вход:  number — номер строки; message — что не так.
    Выход: DataError с готовым текстом (не выбрасывается сама).
    """
    return DataError('строка ' + str(number) + ': ' + message)


def parse_numbers(text, number):
    """Разбирает часть строки в список точных чисел.

    Вход:  text — числа через пробел (может быть пусто); number — номер строки для сообщения.
    Выход: список Fraction.
    Исключение: DataError с номером строки, если встретилось не число.
    """
    try:
        return [parse_number(part) for part in text.split()]
    except DataError as error:
        raise line_error(number, str(error)) from None


def parse_line(line, number):
    """Разбирает строку файла задачи.

    Вход:  line — строка текста; number — её номер в файле.
    Выход: пара (входы, выходы) — два списка Fraction; None для пустой строки и комментария.
    Исключение: DataError с номером строки.
    """
    text = line.strip()
    if not text or text.startswith('#'):
        return None
    if SEPARATOR not in text:
        raise line_error(number, "нет разделителя '|'")
    left, right = text.split(SEPARATOR, 1)
    return parse_numbers(left, number), parse_numbers(right, number)


def task_fingerprint(task):
    """Отпечаток задачи: строка, которая меняется при любом изменении чисел в примерах.

    Вход:  task — задача (поле fingerprint не используется).
    Выход: строка из 16 шестнадцатеричных цифр.
    """
    lines = [' '.join(str(value) for value in inputs) + ' | ' + ' '.join(str(value) for value in outputs)
             for inputs, outputs in task['examples']]
    return hashlib.sha256('\n'.join(lines).encode('utf-8')).hexdigest()[:16]


def load_task(path):
    """Читает задачу из файла и проверяет, что во всех строках одинаковое число входов и выходов.

    Вход:  path — путь к текстовому файлу (объект Path).
    Выход: задача: n_inputs, n_outputs, examples — список пар (входы, выходы), fingerprint.
    Исключение: DataError с описанием неполадки (в том числе если файла нет).
    """
    if not path.is_file():
        raise DataError('файл задачи не найден: ' + str(path))
    examples = []
    shape = None
    for number, line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(), 1):
        pair = parse_line(line, number)
        if pair is None:
            continue
        here = (len(pair[0]), len(pair[1]))
        if shape is None:
            shape = here
        elif here != shape:
            raise line_error(number, 'здесь ' + str(here[0]) + ' входов и ' + str(here[1]) +
                             ' выходов, а в первой строке ' + str(shape[0]) + ' и ' + str(shape[1]))
        examples.append(pair)
    if shape is None:
        raise DataError('в файле задачи нет ни одной пары «входы | выходы»: ' + str(path))
    if shape[1] == 0:
        raise DataError('у задачи должны быть выходы (после разделителя «|»)')
    task = {'n_inputs': shape[0], 'n_outputs': shape[1], 'examples': examples}
    task['fingerprint'] = task_fingerprint(task)
    return task
