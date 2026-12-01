"""Каталог операций — единственное место, где перечислено, из чего строится особь.

Новая операция = одна маленькая функция + одна строка в CATALOG.
Остальная часть программы об операциях не знает: она спрашивает их здесь.
Состав операций минимален: четыре арифметических действия дают любую рациональную зависимость,
сравнение и выбор дают кусочные зависимости; всё остальное (модуль, минимум, максимум, логические «и», «или»)
составляется из них, как из кирпичей.
"""

from collections import namedtuple
from fractions import Fraction

from core.exact import DataError, ZERO

Operation = namedtuple('Operation', ['arity', 'function'])
ONE = Fraction(1)


def op_add(a, b):
    """Сумма двух чисел.

    Вход:  a, b — Fraction.
    Выход: Fraction.
    """
    return a + b


def op_sub(a, b):
    """Разность двух чисел.

    Вход:  a, b — Fraction.
    Выход: Fraction.
    """
    return a - b


def op_mul(a, b):
    """Произведение двух чисел.

    Вход:  a, b — Fraction.
    Выход: Fraction.
    """
    return a * b


def op_div(a, b):
    """Частное двух чисел; деление на ноль даёт ноль (защищённое деление).

    Вход:  a, b — Fraction.
    Выход: Fraction.
    """
    return a / b if b != ZERO else ZERO


def op_less(a, b):
    """Проверка «a меньше b»: единица, если это верно, иначе ноль.

    Вход:  a, b — Fraction.
    Выход: Fraction 1 или 0.
    """
    return ONE if a < b else ZERO


def op_if(condition, then_value, else_value):
    """Выбор одного из двух значений по условию: условие не равно нулю — берётся первое, иначе второе.

    Вход:  condition — Fraction-условие; then_value — значение, когда условие верно; else_value — значение, когда оно ложно.
    Выход: Fraction.
    """
    return then_value if condition != ZERO else else_value


CATALOG = {
    '+': Operation(2, op_add),
    '-': Operation(2, op_sub),
    '*': Operation(2, op_mul),
    '/': Operation(2, op_div),
    '<': Operation(2, op_less),
    'if': Operation(3, op_if),
}


def op_names():
    """Список имён операций в порядке каталога.

    Вход:  —
    Выход: кортеж строк, например ("+", "-", "*", "/", "<", "if").
    """
    return tuple(CATALOG)


def get_operation(name):
    """Операция каталога по её имени.

    Вход:  name — строка-имя операции.
    Выход: Operation с полями arity (число аргументов) и function.
    Исключение: DataError, если такой операции нет.
    """
    if not isinstance(name, str) or name not in CATALOG:
        raise DataError("неизвестная операция: " + repr(name))
    return CATALOG[name]
