"""Точный подбор коэффициентов (core/fit.py): лучшая прямая через точки, постоянная формула, ошибки данных, текст формулы."""

import unittest
from fractions import Fraction

import bootstrap   # должен идти раньше импорта core: настраивает sys.path
from core import fit, tree, tree_text
from core.exact import DataError

X0 = [tree.VAR, 0]


def squared_error(values, targets, pair):
    """Сумма квадратов отклонений прямой a*значение + b — то, что подбор и должен свести к минимуму."""
    return sum((pair[0] * value + pair[1] - target) ** 2 for value, target in zip(values, targets))


class AffineFitTest(unittest.TestCase):
    def test_line_through_two_points(self):
        self.assertEqual(fit.affine_fit([Fraction(1), Fraction(2)], [Fraction(1), Fraction(4)]),
                         (Fraction(3), Fraction(-2)))

    def test_best_line_for_three_points(self):
        values, targets = [1, 2, 3], [2, 4, 5]
        self.assertEqual(fit.affine_fit(values, targets), (Fraction(3, 2), Fraction(2, 3)))
        best = squared_error(values, targets, (Fraction(3, 2), Fraction(2, 3)))
        nudge = Fraction(1, 100)
        for other in ((Fraction(3, 2) + nudge, Fraction(2, 3)), (Fraction(3, 2) - nudge, Fraction(2, 3)),
                      (Fraction(3, 2), Fraction(2, 3) + nudge), (Fraction(3, 2), Fraction(2, 3) - nudge)):
            self.assertLessEqual(best, squared_error(values, targets, other))

    def test_constant_values_give_zero_scale_and_mean_shift(self):
        self.assertEqual(fit.affine_fit([7, 7, 7], [1, 2, 6]), (Fraction(0), Fraction(3)))

    def test_bad_data_is_rejected(self):
        with self.assertRaisesRegex(DataError, 'хотя бы один пример'):
            fit.affine_fit([], [])
        with self.assertRaisesRegex(DataError, 'не совпадает'):
            fit.affine_fit([1], [1, 2])

    def test_plain_pair_changes_nothing(self):
        self.assertEqual(fit.PLAIN, (Fraction(1), Fraction(0)))


class OutputTextTest(unittest.TestCase):
    def test_trivial_coefficients_are_not_printed(self):
        self.assertEqual(tree_text.output_text(X0, fit.PLAIN), 'x0')

    def test_zero_scale_prints_the_constant(self):
        self.assertEqual(tree_text.output_text(X0, (Fraction(0), Fraction(-1, 2))), '(-1/2)')

    def test_scale_and_shift(self):
        self.assertEqual(tree_text.output_text(X0, (Fraction(1), Fraction(3))), '(x0 + 3)')
        self.assertEqual(tree_text.output_text(X0, (Fraction(3), Fraction(0))), '(3 * x0)')
        self.assertEqual(tree_text.output_text(X0, (Fraction(1, 2), Fraction(-5))), '(((1/2) * x0) + (-5))')
        core = ['+', X0, [tree.CONST, Fraction(5)]]
        self.assertEqual(tree_text.output_text(core, (Fraction(1, 2), Fraction(0))), '((1/2) * (x0 + 5))')

    def test_individual_lines(self):
        self.assertEqual(tree_text.individual_lines([X0, [tree.CONST, Fraction(2)]]), ['Выход 0 = x0', 'Выход 1 = 2'])
        self.assertEqual(tree_text.individual_lines([X0], [(Fraction(2), Fraction(1))]), ['Выход 0 = ((2 * x0) + 1)'])


if __name__ == '__main__':
    unittest.main()
