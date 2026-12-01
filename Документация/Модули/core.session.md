# core.session — Состояние программы (session): что эволюция уже сделала и на чём остановилась.

Файл: `core/session.py` (129 строк). Импортирует из core: `core`, `core.evolution`, `core.exact`, `core.storage`, `core.tree`, `core.tree_random`.

## Функции (8)

### `new_session` — строка 17

- **Вход:** task — задача; params — параметры эволюции; rng — генератор случайных чисел.
- **Выход:** session.
- **Вызывает:** `random_individual_for`
- **Вызывают:** `new_progress`

### `random_individual_for` — строка 29

- **Вход:** task — задача; params — параметры эволюции; rng — генератор случайных чисел.
- **Выход:** особь.
- **Вызывает:** `random_individual`
- **Вызывают:** `new_session`

### `rng_to_data` — строка 38

- **Вход:** rng — генератор random.Random.
- **Выход:** список, пригодный для json.dumps.
- **Вызывает:** —
- **Вызывают:** `session_to_data`

### `rng_from_data` — строка 48

- **Вход:** data — результат rng_to_data.
- **Выход:** random.Random, продолжающий ту же случайную последовательность.
- **Исключение:** DataError, если данные испорчены.
- **Вызывает:** —
- **Вызывают:** `session_from_data`

### `session_to_data` — строка 63

- **Вход:** session — состояние; rng — генератор случайных чисел.
- **Выход:** словарь, пригодный для json.dumps.
- **Вызывает:** `rng_to_data`, `tree_to_data`
- **Вызывают:** `do_save_population`, `save_progress`

### `saved_shape` — строка 81

- **Вход:** data — данные из файла сохранения.
- **Выход:** кортеж (n_inputs, n_outputs) или None, если файл устроен не как сохранение.
- **Вызывает:** —
- **Вызывают:** `do_load_population`, `load_progress`

### `population_from_data` — строка 95

- **Вход:** data — данные из файла сохранения; n_inputs, n_outputs — размеры задачи, для которой популяция предназначена.
- **Выход:** список особей.
- **Исключение:** DataError с описанием первой найденной неполадки.
- **Вызывает:** `tree_from_data`
- **Вызывают:** `session_from_data`

### `session_from_data` — строка 116

- **Вход:** data — данные из файла сохранения; task — текущая задача (число входов и выходов должно совпадать, см. saved_shape).
- **Выход:** пара (session, rng).
- **Исключение:** DataError с описанием неполадки.
- **Вызывает:** `clean_params`, `population_from_data`, `rng_from_data`
- **Вызывают:** `do_load_population`, `load_progress`

## Ветвь кода модуля

```
- new_session
  - random_individual_for
    - random_individual
      - random_tree
        - get_operation
        - op_names
        - random_leaf
- session_to_data
  - rng_to_data
  - tree_to_data
    - children
- saved_shape
- session_from_data
  - clean_params
  - population_from_data
    - tree_from_data
      - get_operation
      - parse_number
  - rng_from_data
```
