"""Дерево: структура, пути, замена узла, точное вычисление, текст, сериализация с проверкой."""

import unittest
from fractions import Fraction

import bootstrap   # должен идти раньше импорта core: настраивает sys.path
from core import catalog, exact, tree, tree_text

X0 = [tree.VAR, 0]
X1 = [tree.VAR, 1]
TWO = [tree.CONST, Fraction(2)]
HALF = [tree.CONST, Fraction(1, 2)]
SUM = ['+', X0, X1]
FORMULA = ['*', SUM, HALF]                      # (x0 + x1) / 2


class StructureTest(unittest.TestCase):
    def test_children_size_depth(self):
        self.assertEqual(tree.children(X0), [])
        self.assertEqual(tree.children(SUM), [X0, X1])
        self.assertEqual(tree.size(FORMULA), 5)
        self.assertEqual(tree.depth(FORMULA), 3)
        self.assertEqual(tree.depth(X0), 1)

    def test_all_paths_cover_every_node(self):
        self.assertEqual(sorted(tree.all_paths(FORMULA)), [(), (0,), (0, 0), (0, 1), (1,)])

    def test_get_node(self):
        self.assertEqual(tree.get_node(FORMULA, ()), FORMULA)
        self.assertEqual(tree.get_node(FORMULA, (0, 1)), X1)
        self.assertEqual(tree.get_node(FORMULA, (1,)), HALF)

    def test_with_node_replaces_and_keeps_original(self):
        changed = tree.with_node(FORMULA, (0, 1), TWO)
        self.assertEqual(changed, ['*', ['+', X0, TWO], HALF])
        self.assertEqual(FORMULA, ['*', ['+', X0, X1], HALF])       # исходное дерево не тронуто
        self.assertEqual(tree.with_node(FORMULA, (), X0), X0)       # замена корня


class EvaluateTest(unittest.TestCase):
    def test_exact_value(self):
        self.assertEqual(tree.evaluate(FORMULA, [Fraction(1, 3), Fraction(1)]), Fraction(2, 3))
        self.assertEqual(tree.evaluate(TWO, []), Fraction(2))

    def test_division_by_zero_gives_zero(self):
        self.assertEqual(tree.evaluate(['/', TWO, [tree.CONST, Fraction(0)]], []), Fraction(0))
        self.assertEqual(tree.evaluate(['/', TWO, TWO], []), Fraction(1))

    def test_every_catalog_operation_is_known(self):
        self.assertEqual({name: catalog.get_operation(name).arity for name in catalog.op_names()},
                         {'+': 2, '-': 2, '*': 2, '/': 2, '<': 2, 'if': 3})
        with self.assertRaises(exact.DataError):
            catalog.get_operation('%')

    def test_comparison_and_choice(self):
        self.assertEqual(tree.evaluate(['<', X0, TWO], [Fraction(1, 3)]), Fraction(1))
        self.assertEqual(tree.evaluate(['<', X0, TWO], [Fraction(2)]), Fraction(0))       # равенство — не «меньше»
        piecewise = ['if', ['<', X0, TWO], ['*', X0, X0], ['-', ['*', TWO, X0], [tree.CONST, Fraction(1)]]]
        self.assertEqual(tree.evaluate(piecewise, [Fraction(1)]), Fraction(1))             # x*x при x < 2
        self.assertEqual(tree.evaluate(piecewise, [Fraction(4)]), Fraction(7))             # 2*x - 1 иначе
        self.assertEqual(tree.evaluate(['if', [tree.CONST, Fraction(0)], TWO, X0], [Fraction(5)]), Fraction(5))
        self.assertEqual(tree.evaluate(['if', [tree.CONST, Fraction(-7)], TWO, X0], [Fraction(5)]), Fraction(2))


class CatalogTest(unittest.TestCase):
    def test_operations_are_exact(self):
        a, b = Fraction(1, 3), Fraction(2, 5)
        self.assertEqual(catalog.op_add(a, b), Fraction(11, 15))
        self.assertEqual(catalog.op_sub(a, b), Fraction(-1, 15))
        self.assertEqual(catalog.op_mul(a, b), Fraction(2, 15))
        self.assertEqual(catalog.op_div(a, b), Fraction(5, 6))
        self.assertEqual(catalog.op_less(a, b), Fraction(1))
        self.assertEqual(catalog.op_less(b, a), Fraction(0))
        self.assertEqual(catalog.op_if(Fraction(3, 7), a, b), a)
        self.assertEqual(catalog.op_if(Fraction(0), a, b), b)


class TextTest(unittest.TestCase):
    def test_node_text(self):
        self.assertEqual(tree_text.node_text(FORMULA), '((x0 + x1) * (1/2))')
        self.assertEqual(tree_text.node_text(X1), 'x1')
        self.assertEqual(tree_text.node_text([tree.CONST, Fraction(-3)]), '-3')
        self.assertEqual(tree_text.node_text(['<', X0, TWO]), '(x0 < 2)')
        self.assertEqual(tree_text.node_text(['if', ['<', X0, TWO], X0, ['-', X0, TWO]]), 'if((x0 < 2), x0, (x0 - 2))')

    def test_negative_constant_is_bracketed(self):
        self.assertEqual(tree_text.node_text(['-', X0, [tree.CONST, Fraction(-1, 2)]]), '(x0 - (-1/2))')

    def test_individual_lines(self):
        self.assertEqual(tree_text.individual_lines([FORMULA, TWO]), ['Выход 0 = ((x0 + x1) * (1/2))', 'Выход 1 = 2'])


class DataTest(unittest.TestCase):
    def test_round_trip(self):
        self.assertEqual(tree.tree_from_data(tree.tree_to_data(FORMULA), 2), FORMULA)

    def test_data_is_json_friendly(self):
        import json
        self.assertEqual(json.loads(json.dumps(tree.tree_to_data(FORMULA))), ['*', ['+', ['x', 0], ['x', 1]], ['c', '1/2']])

    def test_broken_data_is_rejected(self):
        broken = ['', ['x'], ['x', 5], ['x', -1], ['c'], ['c', 2], ['c', 'abc'], ['%', X0, X1], ['+', X0],
                  ['+', X0, X1, X1], 'x0', [['+'], X0], ['if', X0], ['if', X0, X1], ['<', X0]]
        for data in broken:
            with self.assertRaises(exact.DataError, msg=repr(data)):
                tree.tree_from_data(data, 2)


if __name__ == '__main__':
    unittest.main()
