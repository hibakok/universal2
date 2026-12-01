"""Точные числа: разбор текста без потери цифр, десятичная запись, сообщения для человека."""

import unittest
from fractions import Fraction

import bootstrap   # должен идти раньше импорта core: настраивает sys.path
from core import exact


class ParseNumberTest(unittest.TestCase):
    def test_integers_and_decimals_are_exact(self):
        self.assertEqual(exact.parse_number('3'), Fraction(3))
        self.assertEqual(exact.parse_number('-0.25'), Fraction(-1, 4))
        self.assertEqual(exact.parse_number('0.1'), Fraction(1, 10))   # не 0.1000000000000000055

    def test_fractions_and_exponents(self):
        self.assertEqual(exact.parse_number('1/3'), Fraction(1, 3))
        self.assertEqual(exact.parse_number('1e-3'), Fraction(1, 1000))
        self.assertEqual(exact.parse_number('-2E2'), Fraction(-200))
        self.assertEqual(exact.parse_number(' 5 '), Fraction(5))

    def test_many_digits_survive(self):
        digits = '0.' + '1234567890' * 20
        self.assertEqual(exact.parse_number(digits), Fraction(int('1234567890' * 20), 10 ** 200))

    def test_bad_text_raises_data_error(self):
        for bad in ('', 'abc', 'nan', 'inf', '1/0', '1..2', '--3', None, 1.5):
            with self.assertRaises(exact.DataError, msg=repr(bad)):
                exact.parse_number(bad)


class DecimalTextTest(unittest.TestCase):
    def test_rounding_to_nearest(self):
        self.assertEqual(exact.decimal_text(Fraction(2, 3), 4), '0.6667')
        self.assertEqual(exact.decimal_text(Fraction(-2, 3), 4), '-0.6667')
        self.assertEqual(exact.decimal_text(Fraction(1, 200), 2), '0.01')        # ровно половина: вверх
        self.assertEqual(exact.decimal_text(Fraction(-1, 200), 2), '-0.01')
        self.assertEqual(exact.decimal_text(Fraction(1, 2000), 2), '0.00')

    def test_carry_into_whole_part(self):
        self.assertEqual(exact.decimal_text(Fraction(19999999999, 10000000000), 3), '2.000')
        self.assertEqual(exact.decimal_text(Fraction(999, 1000), 2), '1.00')

    def test_integer_has_no_fraction_part(self):
        self.assertEqual(exact.decimal_text(Fraction(5)), '5')
        self.assertEqual(exact.decimal_text(Fraction(-5)), '-5')
        self.assertEqual(exact.decimal_text(Fraction(0)), '0')

    def test_zero_digits(self):
        self.assertEqual(exact.decimal_text(Fraction(7, 2), 0), '4')
        self.assertEqual(exact.decimal_text(Fraction(3, 2), 0), '2')

    def test_padding(self):
        self.assertEqual(exact.decimal_text(Fraction(1, 8), 5), '0.12500')


class NumberTextTest(unittest.TestCase):
    def test_integer_is_short(self):
        self.assertEqual(exact.number_text(Fraction(6)), '6')

    def test_fraction_is_exact_and_approximate(self):
        self.assertEqual(exact.number_text(Fraction(1, 3)), '1/3 (это приблизительно 0.333333333333)')


if __name__ == '__main__':
    unittest.main()
