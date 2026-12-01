"""Случайные деревья: предсказуемость по зерну, границы глубины, неизменность исходников, мутации, скрещивание."""

import copy
import random
import unittest
from fractions import Fraction

import bootstrap   # должен идти раньше импорта core: настраивает sys.path
from core import catalog, tree, tree_random


def node_types(node):
    """Множество видов узлов дерева."""
    return {tree.get_node(node, path)[0] for path in tree.all_paths(node)}


class RandomTreeTest(unittest.TestCase):
    def test_same_seed_gives_same_trees(self):
        first = [tree_random.random_tree(random.Random(7), 2, 5) for _ in range(50)]
        second = [tree_random.random_tree(random.Random(7), 2, 5) for _ in range(50)]
        self.assertEqual(first, second)

    def test_depth_limit_holds(self):
        rng = random.Random(1)
        for depth in (1, 2, 5):
            for _ in range(200):
                self.assertLessEqual(tree.depth(tree_random.random_tree(rng, 3, depth)), depth)

    def test_uses_inputs_and_constants(self):
        rng = random.Random(2)
        seen = set()
        for _ in range(100):
            seen |= node_types(tree_random.random_tree(rng, 2, 4))
        self.assertTrue({'c', 'x', '+', '-', '*', '/'} <= seen)

    def test_no_inputs_means_constants_only(self):
        rng = random.Random(3)
        for _ in range(50):
            self.assertNotIn('x', node_types(tree_random.random_tree(rng, 0, 4)))

    def test_constant_pool_is_bounded_and_sorted(self):
        pool = tree_random.CONSTANT_POOL
        self.assertEqual(pool, sorted(set(pool)))
        self.assertTrue(all(abs(value) <= 9 for value in pool))
        self.assertIn(Fraction(1, 2), pool)
        self.assertIn(Fraction(0), pool)


class ChangeTest(unittest.TestCase):
    def setUp(self):
        self.rng = random.Random(11)
        self.tree = ['+', ['*', [tree.VAR, 0], [tree.CONST, Fraction(3)]], [tree.VAR, 1]]

    def test_changes_never_touch_the_original(self):
        original = copy.deepcopy(self.tree)
        other = ['-', [tree.VAR, 1], [tree.CONST, Fraction(2)]]
        for changed in (tree_random.mutate_point(self.tree, self.rng, 2),
                        tree_random.mutate_subtree(self.tree, self.rng, 2),
                        tree_random.mutate(self.tree, self.rng, 2),
                        tree_random.crossover(self.tree, other, self.rng)):
            self.assertEqual(self.tree, original)
        self.assertEqual(other, ['-', [tree.VAR, 1], [tree.CONST, Fraction(2)]])

    def test_point_mutation_changes_exactly_one_node(self):
        for _ in range(50):
            changed = tree_random.mutate_point(self.tree, self.rng, 2)
            self.assertEqual(tree.size(changed), tree.size(self.tree))
            self.assertEqual(tree.depth(changed), tree.depth(self.tree))
            self.assertNotEqual(changed, self.tree)

    def test_point_mutation_keeps_operation_arity(self):
        for _ in range(50):
            changed = tree_random.mutate_point(self.tree, self.rng, 2)
            for path in tree.all_paths(changed):
                node = tree.get_node(changed, path)
                if node[0] not in (tree.CONST, tree.VAR):
                    self.assertEqual(len(node) - 1, catalog.get_operation(node[0]).arity)

    def test_subtree_mutation_changes_one_place(self):
        changed = tree_random.mutate_subtree(self.tree, self.rng, 2)
        self.assertIn(changed[0], catalog.op_names() + (tree.CONST, tree.VAR))
        self.assertNotEqual(changed, self.tree)

    def test_point_mutation_takes_constants_from_the_pool_only(self):
        # Числовая мутация констант пробовалась и была отменена: подстроенные числа уводили эволюцию в сторону (см. журнал).
        for _ in range(100):
            changed = tree_random.mutate_point(['+', ['c', Fraction(7)], [tree.VAR, 0]], self.rng, 1)
            for path in tree.all_paths(changed):
                node = tree.get_node(changed, path)
                if node[0] == tree.CONST:
                    self.assertIn(node[1], tree_random.CONSTANT_POOL)

    def test_crossover_takes_material_from_both(self):
        donor = ['/', [tree.CONST, Fraction(7)], [tree.VAR, 1]]
        seen = set()
        for _ in range(30):
            seen.add(str(tree_random.crossover(self.tree, donor, self.rng)))
        self.assertTrue(any('7' in text for text in seen))            # материал донора внедряётся

    def test_changed_node_is_always_different_and_keeps_type(self):
        for node in ([tree.CONST, Fraction(1)], [tree.CONST, Fraction(0)], [tree.VAR, 0], [tree.VAR, 1],
                     ['+', [tree.VAR, 0], [tree.VAR, 1]], ['-', [tree.VAR, 0], [tree.VAR, 1]]):
            for _ in range(20):
                other = tree_random.changed_node(self.rng, node, 2)
                self.assertNotEqual(other, node)
                self.assertEqual(len(other), len(node))
                if node[0] in ('+', '-'):
                    self.assertEqual(other[1:], node[1:])
                else:
                    self.assertEqual(other[0], node[0])

    def test_changed_node_without_inputs_switches_variable_to_constant(self):
        other = tree_random.changed_node(self.rng, [tree.VAR, 0], 0)
        self.assertEqual(other[0], tree.CONST)

    def test_other_index_never_returns_current(self):
        for current in range(4):
            picked = {tree_random.other_index(self.rng, current, 4) for _ in range(100)}
            self.assertEqual(picked, {0, 1, 2, 3} - {current})


class IndividualTest(unittest.TestCase):
    def test_individual_has_one_tree_per_output(self):
        made = tree_random.random_individual(random.Random(5), 2, 3, 4)
        self.assertEqual(len(made), 3)
        self.assertTrue(all(tree.depth(one) <= 4 for one in made))

    def test_mutation_of_individual_changes_one_output(self):
        rng = random.Random(6)
        made = tree_random.random_individual(rng, 2, 3, 4)
        changed = tree_random.mutate_individual(made, rng, 2)
        self.assertEqual(sum(a != b for a, b in zip(made, changed)), 1)

    def test_crossover_of_individuals_changes_one_output(self):
        rng = random.Random(8)
        first = tree_random.random_individual(rng, 2, 3, 4)
        second = tree_random.random_individual(rng, 2, 3, 4)
        child = tree_random.crossover_individuals(first, second, rng)
        self.assertLessEqual(sum(a != b for a, b in zip(first, child)), 1)


if __name__ == '__main__':
    unittest.main()
