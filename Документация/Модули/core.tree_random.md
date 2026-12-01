# core.tree_random — Случайные деревья и случайные изменения: создание, мутация, скрещивание.

Файл: `core/tree_random.py` (150 строк). Импортирует из core: `core`, `core.catalog`, `core.tree`.

## Функции (12)

### `make_constant_pool` — строка 14

- **Вход:** —
- **Выход:** отсортированный список Fraction.
- **Вызывает:** —
- **Вызывают:** — (вершина ветви)

### `random_leaf` — строка 31

- **Вход:** rng — генератор случайных чисел; n_inputs — число входов особи.
- **Выход:** дерево из одного узла.
- **Вызывает:** —
- **Вызывают:** `changed_node`, `random_tree`

### `random_tree` — строка 42

- **Вход:** rng — генератор случайных чисел; n_inputs — число входов особи; max_depth — предельная глубина.
- **Выход:** дерево глубины не больше max_depth.
- **Вызывает:** `get_operation`, `op_names`, `random_leaf`
- **Вызывают:** `mutate_subtree`, `random_individual`

### `other_index` — строка 55

- **Вход:** rng — генератор случайных чисел; current — текущий номер; count — сколько всего номеров (не меньше 2).
- **Выход:** целое число.
- **Вызывает:** —
- **Вызывают:** `changed_node`

### `changed_node` — строка 65

- **Вход:** rng — генератор случайных чисел; node — узел дерева; n_inputs — число входов особи.
- **Выход:** новый узел, отличный от исходного; аргументы операции сохраняются. Если менять нечего (единственная операция своей арности), возвращается копия исходного узла.
- **Вызывает:** `get_operation`, `op_names`, `other_index`, `random_leaf`
- **Вызывают:** `mutate_point`

### `mutate_point` — строка 81

- **Вход:** tree_node — дерево; rng — генератор случайных чисел; n_inputs — число входов особи.
- **Выход:** новое дерево.
- **Вызывает:** `all_paths`, `changed_node`, `get_node`, `with_node`
- **Вызывают:** `mutate`

### `mutate_subtree` — строка 91

- **Вход:** tree_node — дерево; rng — генератор случайных чисел; n_inputs — число входов особи.
- **Выход:** новое дерево.
- **Вызывает:** `all_paths`, `random_tree`, `with_node`
- **Вызывают:** `mutate`

### `mutate` — строка 101

- **Вход:** tree_node — дерево; rng — генератор случайных чисел; n_inputs — число входов особи.
- **Выход:** новое дерево.
- **Вызывает:** `mutate_point`, `mutate_subtree`
- **Вызывают:** `mutate_individual`

### `crossover` — строка 110

- **Вход:** tree_a, tree_b — деревья; rng — генератор случайных чисел.
- **Выход:** новое дерево на основе tree_a.
- **Вызывает:** `all_paths`, `get_node`, `with_node`
- **Вызывают:** `crossover_individuals`

### `random_individual` — строка 120

- **Вход:** rng — генератор случайных чисел; n_inputs — число входов; n_outputs — число выходов; max_depth — предельная глубина.
- **Выход:** особь (список деревьев).
- **Вызывает:** `random_tree`
- **Вызывают:** `make_child`, `random_individual_for`

### `mutate_individual` — строка 129

- **Вход:** individual — особь; rng — генератор случайных чисел; n_inputs — число входов особи.
- **Выход:** новая особь.
- **Вызывает:** `mutate`
- **Вызывают:** `make_child`

### `crossover_individuals` — строка 141

- **Вход:** first, second — особи; rng — генератор случайных чисел.
- **Выход:** новая особь на основе first.
- **Вызывает:** `crossover`
- **Вызывают:** `make_child`

## Ветвь кода модуля

```
- make_constant_pool
- random_individual
  - random_tree
    - get_operation
    - op_names
    - random_leaf
- mutate_individual
  - mutate
    - mutate_point
      - all_paths
        - children
      - changed_node
        - get_operation
        - op_names
        - other_index
        - random_leaf
      - get_node
      - with_node
    - mutate_subtree
      - random_tree
- crossover_individuals
  - crossover
    - all_paths
      - children
    - get_node
    - with_node
```
