"""Точные коэффициенты: множитель и сдвиг, при которых формула лучше всего совпадает с нужными числами.

Если формула на примерах даёт числа value_i, а нужно target_i, ищутся такие a и b, что сумма квадратов
отклонений (a*value_i + b - target_i) наименьшая (метод наименьших квадратов, решение точное, дробями).
Так эволюции не нужно искать два числа: она ищет только формулу, а числа подбираются сами.
"""

from fractions import Fraction

from core.exact import DataError, ZERO

PLAIN = (Fraction(1), Fraction(0))     # «без подбора»: формула умножается на 1 и не сдвигается


def affine_fit(values, targets):
    """Пара (множитель, сдвиг), дающая наименьшую сумму квадратов отклонений a*value + b от target.

    Вход:  values — числа формулы на примерах, список Fraction; targets — нужные числа на тех же примерах, список Fraction той же длины.
    Выход: пара Fraction (a, b). Если все числа формулы равны (множитель не имеет значения), a равен нулю, а b — среднее нужных чисел.
    Исключение: DataError, если нет ни одного примера или длины списков различны.
    """
    if len(values) != len(targets):
        raise DataError('число значений формулы не совпадает с числом нужных чисел')
    if not values:
        raise DataError('для подбора коэффициентов нужен хотя бы один пример')
    count = len(values)
    sum_x = sum(values, ZERO)
    sum_y = sum(targets, ZERO)
    sum_xx = sum((value * value for value in values), ZERO)
    sum_xy = sum((value * target for value, target in zip(values, targets)), ZERO)
    spread = count * sum_xx - sum_x * sum_x       # ноль, когда все числа формулы равны
    if spread == ZERO:
        return ZERO, sum_y / count
    scale = (count * sum_xy - sum_x * sum_y) / spread
    return scale, (sum_y - scale * sum_x) / count
