"""Консоль: печать, чтение строк, целых и точных чисел, пауза перед закрытием окна.

Вывод содержит только русские и латинские буквы, цифры и знаки препинания:
такой текст одинаково хорошо выглядит в любой консоли Windows, Linux и macOS.
"""

from core.exact import DataError, parse_number


def write(text=''):
    """Печатает строку на экран.

    Вход:  text — строка (по умолчанию пустая, то есть пустая строка на экране).
    Выход: —
    """
    print(text)


def read_line(prompt):
    """Читает одну строку, показав приглашение.

    Вход:  prompt — текст приглашения.
    Выход: строка без конечного перевода строки.
    Исключение: EOFError, если ввод закончился.
    """
    return input(prompt)


def pause(message='Нажмите Enter, чтобы закрыть программу...'):
    """Ждёт нажатия Enter, чтобы окно не закрылось раньше, чем пользователь прочтёт текст.

    Вход:  message — текст приглашения.
    Выход: —
    """
    try:
        input(message)
    except EOFError:
        write()


def read_int(text, minimum=1):
    """Целое число из текста.

    Вход:  text — строка, введённая пользователем; minimum — наименьшее допустимое значение.
    Выход: целое число или None, если это не целое число или оно меньше minimum.
    """
    try:
        value = int(text.strip())
    except ValueError:
        return None
    return value if value >= minimum else None


def read_numbers(text):
    """Точные числа из текста: через пробел.

    Вход:  text — строка, введённая пользователем, например "2 -0.5 1/3".
    Выход: список Fraction или None, если встретилось не число.
    """
    try:
        return [parse_number(part) for part in text.split()]
    except DataError:
        return None
