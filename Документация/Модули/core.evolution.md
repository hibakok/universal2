# core.evolution — Эволюция: оценка популяции, отбор и получение одного поколения.

Файл: `core/evolution.py` (175 строк). Импортирует из core: `core`, `core.individual`, `core.tree_random`.

## Функции (10)

### `clean_params` — строка 42

- **Вход:** saved — словарь params из файла сохранения (содержимое любое, даже испорченное) или None.
- **Выход:** копия PARAMS, в которой заменены лишь те ключи, у которых в saved целое число в допустимых пределах; если все веса равны нулю, веса берутся обычные.
- **Вызывает:** —
- **Вызывают:** `session_from_data`

### `fit_on` — строка 60

- **Вход:** params — параметры эволюции.
- **Выход:** True или False.
- **Вызывает:** —
- **Вызывают:** `best_of`, `coefficients`, `fitted_for`, `individual_error`, `judge_individual`, `judge_output`, `judging`, `next_generation`, `run_generations`

### `exact_mode` — строка 69

- **Вход:** params — параметры эволюции.
- **Выход:** целое число 0, 1 или 2 (значения больше 2 считаются как 2).
- **Вызывает:** —
- **Вызывают:** `best_of`, `judging`, `next_generation`, `run_generations`

### `order_key` — строка 78

- **Вход:** record — запись (ошибка, размер, особь, число не угаданных точно чисел); mode — режим (exact_mode); count — сколько чисел сравнивалось у этой особи.
- **Выход:** кортеж: меньше — лучше.
- **Вызывает:** `size`
- **Вызывают:** `rank`

### `rank` — строка 95

- **Вход:** population — список особей; task — задача; fit — судить формулы с подобранными коэффициентами (True) или как есть; mode — режим точных попаданий (exact_mode).
- **Выход:** список записей (ошибка, размер, особь).
- **Вызывает:** `individual_size`, `judge_individual`, `order_key`
- **Вызывают:** `best_of`, `next_generation`, `run_generations`

### `best_of` — строка 110

- **Вход:** state — session (ключи population, task, params).
- **Выход:** запись.
- **Вызывает:** `exact_mode`, `fit_on`, `rank`
- **Вызывают:** `best_formulas`

### `tournament_select` — строка 119

- **Вход:** ranked — результат rank; rng — генератор случайных чисел; tournament_size — число особей в турнире.
- **Выход:** особь.
- **Вызывает:** —
- **Вызывают:** `make_child`

### `choose_mode` — строка 130

- **Вход:** rng — генератор случайных чисел; params — параметры эволюции.
- **Выход:** строка "crossover", "mutation" или "random".
- **Вызывает:** —
- **Вызывают:** `make_child`

### `make_child` — строка 145

- **Вход:** ranked — результат rank; rng — генератор случайных чисел; task — задача; params — параметры эволюции.
- **Выход:** особь глубины не больше params["max_depth"]; слишком глубокий результат заменяется родителем.
- **Вызывает:** `choose_mode`, `crossover_individuals`, `individual_depth`, `mutate_individual`, `random_individual`, `tournament_select`
- **Вызывают:** `next_generation`

### `next_generation` — строка 166

- **Вход:** ranked — результат rank; task — задача; params — параметры эволюции; rng — генератор случайных чисел.
- **Выход:** новый результат rank той же длины; его лучшая особь не хуже прежней по ключу order_key.
- **Вызывает:** `exact_mode`, `fit_on`, `make_child`, `rank`
- **Вызывают:** `run_generations`

## Ветвь кода модуля

```
- clean_params
- best_of
  - exact_mode
  - fit_on
  - rank
    - individual_size
      - size
        - children
    - judge_individual
      - judge_output
        - affine_fit
        - form_cost
        - output_judgement
      - output_values
        - evaluate
          - get_operation
      - target_values
    - order_key
- next_generation
  - exact_mode
  - fit_on
  - make_child
    - choose_mode
    - crossover_individuals
      - crossover
        - all_paths
          - children
        - get_node
        - with_node
    - individual_depth
      - depth
    - mutate_individual
      - mutate
        - mutate_point
          - changed_node
            - get_operation
            - op_names
            - other_index
            - random_leaf
        - mutate_subtree
          - random_tree
    - random_individual
    - tournament_select
  - rank
    - individual_size
      - size
    - judge_individual
      - judge_output
        - affine_fit
        - form_cost
        - output_judgement
      - output_values
        - evaluate
      - target_values
    - order_key
```
