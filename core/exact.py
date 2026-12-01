"""Точное число: разбор текста в дробь и десятичная печать без потери точности.

Все величины в программе — это fractions.Fraction (рациональные числа без округления).
Модуль не использует числа с плавающей точкой вообще.
"""

from fractions import Fraction

ZERO = Fraction(0)


class DataError(Exception):
    """Ошибка в текстовых данных: файл задачи, файл сохранения, ввод пользователя."""


def parse_number(text):
    """Превращает текст в точную дробь, не теряя ни одной цифры.

    Вход:  text — строка, например "3", "-0.25", "1/3", "1e-3".
    Выход: Fraction — точное значение.
    Исключение: DataError, если аргумент не строка или не является числом (число с плавающей точкой не принимается: оно неточное).
    """
    if not isinstance(text, str):
        raise DataError('ожидался текст числа, а получено: ' + type(text).__name__)
    try:
        return Fraction(text)
    except (ValueError, ZeroDivisionError):
        raise DataError("это не число: " + repr(text)) from None


def decimal_text(value, digits=12):
    """Приближённая десятичная запись дроби с указанным числом знаков после запятой.

    Вход:  value — Fraction; digits — целое число знаков после запятой, не меньше 0.
    Выход: строка вида "-2.333333333333" (округление к ближайшему делением целых чисел); целое число печатается без дробной части.
    """
    negative = value < 0
    sign = '-' if negative else ''
    value = abs(value)
    whole = value.numerator // value.denominator
    rest = value - whole
    if rest == 0:
        return sign + str(whole)
    scaled = rest * 10 ** digits
    units = (2 * scaled.numerator + scaled.denominator) // (2 * scaled.denominator)
    if units == 10 ** digits:
        whole, units = whole + 1, 0
    if digits == 0:
        return sign + str(whole)
    return sign + str(whole) + '.' + str(units).rjust(digits, '0')


def number_text(value):
    """Читаемая запись числа: целое печатается коротко, дробь — точно и приблизительно.

    Вход:  value — Fraction.
    Выход: строка: "5" для целого, иначе "1/3 (это приблизительно 0.333333333333)".
    """
    if value.denominator == 1:
        return str(value.numerator)
    return str(value) + ' (это приблизительно ' + decimal_text(value) + ')'
