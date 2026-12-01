# core.tree — Дерево — представление одной формулы; особь состоит из нескольких деревьев (по одному на выход).

Файл: `core/tree.py` (132 строк). Импортирует из core: `core`, `core.catalog`, `core.exact`.

## Функции (9)

### `children` — строка 16

- **Вход:** node — узел дерева.
- **Выход:** список узлов-потомков; у константы и у входа он пуст.
- **Вызывает:** —
- **Вызывают:** `all_paths`, `depth`, `node_text`, `size`, `tree_to_data`

### `size` — строка 27

- **Вход:** node — дерево.
- **Выход:** целое число, не меньшее 1.
- **Вызывает:** `children`
- **Вызывают:** `best_individual_lines`, `individual_size`, `order_key`, `progress_line`

### `depth` — строка 36

- **Вход:** node — дерево.
- **Выход:** целое число, не меньшее 1.
- **Вызывает:** `children`
- **Вызывают:** `individual_depth`

### `all_paths` — строка 45

- **Вход:** node — дерево.
- **Выход:** список кортежей; пустой кортеж — сам корень, (1, 0) — первый аргумент второго аргумента корня.
- **Вызывает:** `children`
- **Вызывают:** `crossover`, `mutate_point`, `mutate_subtree`

### `get_node` — строка 58

- **Вход:** node — дерево; path — кортеж номеров аргументов (см. all_paths).
- **Выход:** узел дерева.
- **Вызывает:** —
- **Вызывают:** `crossover`, `mutate_point`

### `with_node` — строка 69

- **Вход:** node — дерево; path — кортеж номеров аргументов; replacement — новое поддерево.
- **Выход:** новое дерево; исходное дерево не изменяется.
- **Вызывает:** —
- **Вызывают:** `crossover`, `mutate_point`, `mutate_subtree`

### `evaluate` — строка 83

- **Вход:** node — дерево; inputs — список Fraction (входы особи).
- **Выход:** Fraction.
- **Вызывает:** `get_operation`
- **Вызывают:** `evaluate_individual`, `output_values`

### `tree_to_data` — строка 98

- **Вход:** node — дерево.
- **Выход:** вложенные списки, пригодные для json.dumps.
- **Вызывает:** `children`
- **Вызывают:** `session_to_data`

### `tree_from_data` — строка 111

- **Вход:** data — вложенные списки; n_inputs — сколько входов у особи (для проверки номеров).
- **Выход:** дерево.
- **Исключение:** DataError с описанием первой найденной неполадки.
- **Вызывает:** `get_operation`, `parse_number`
- **Вызывают:** `population_from_data`

## Ветвь кода модуля

```
- size
  - children
- depth
  - children
- all_paths
  - children
- get_node
- with_node
- evaluate
  - get_operation
- tree_to_data
  - children
- tree_from_data
  - get_operation
  - parse_number
```
