# core.menu — Главное меню: пять пунктов и обработка каждого из них.

Файл: `core/menu.py` (227 строк). Импортирует из core: `core`, `core.console`, `core.evolution_run`, `core.exact`, `core.individual`, `core.paths`, `core.progress`, `core.report`, `core.session`, `core.storage`, `core.task`.

## Функции (11)

### `ask` — строка 22

- **Вход:** context — контекст программы; prompt — приглашение.
- **Выход:** строка.
- **Вызывает:** —
- **Вызывают:** `ask_path`, `do_evolve`, `read_inputs`, `run_menu`

### `show_menu` — строка 31

- **Вход:** context — контекст программы.
- **Выход:** —
- **Вызывает:** `say`
- **Вызывают:** `run_menu`

### `ensure_task` — строка 44

- **Вход:** context — контекст программы.
- **Выход:** задача или None, если файл задачи не читается (тогда пользователю показана причина).
- **Вызывает:** `load_task`, `say`
- **Вызывают:** `do_evolve`, `do_load_population`, `do_save_best`, `do_save_population`, `do_test_best`

### `ask_path` — строка 59

- **Вход:** context — контекст программы; prompt — приглашение; default_name — имя файла по умолчанию.
- **Выход:** Path — полный путь.
- **Вызывает:** `ask`, `resolve_path`
- **Вызывают:** `do_load_population`, `do_save_best`, `do_save_population`

### `read_inputs` — строка 69

- **Вход:** context — контекст программы; n_inputs — сколько чисел нужно.
- **Выход:** список Fraction, или None, если пользователь набрал «выход».
- **Вызывает:** `ask`, `plural`, `read_numbers`, `say`
- **Вызывают:** `do_test_best`

### `do_evolve` — строка 88

- **Вход:** context — контекст программы.
- **Выход:** —
- **Вызывает:** `ask`, `describe_task`, `ensure_session`, `ensure_task`, `read_int`, `report_event`, `run_generations`, `save_progress`, `say`, `show_best`
- **Вызывают:** `run_menu`

### `do_test_best` — строка 114

- **Вход:** context — контекст программы.
- **Выход:** —
- **Вызывает:** `best_formulas`, `ensure_task`, `evaluate_individual`, `outputs_line`, `read_inputs`, `require_session`, `say`
- **Вызывают:** `run_menu`

### `do_save_best` — строка 134

- **Вход:** context — контекст программы.
- **Выход:** —
- **Вызывает:** `ask_path`, `best_formulas`, `best_individual_lines`, `ensure_task`, `exact_hits`, `exact_text`, `require_session`, `say`, `write_text`
- **Вызывают:** `run_menu`

### `do_save_population` — строка 157

- **Вход:** context — контекст программы.
- **Выход:** —
- **Вызывает:** `ask_path`, `describe_population`, `ensure_task`, `require_session`, `save_json`, `say`, `session_to_data`
- **Вызывают:** `run_menu`

### `do_load_population` — строка 177

- **Вход:** context — контекст программы.
- **Выход:** —
- **Вызывает:** `adopt`, `ask_path`, `describe_population`, `ensure_task`, `load_json`, `saved_shape`, `say`, `session_from_data`, `show_best`
- **Вызывают:** `run_menu`

### `run_menu` — строка 211

- **Вход:** context — контекст программы.
- **Выход:** —
- **Вызывает:** `ask`, `do_evolve`, `do_load_population`, `do_save_best`, `do_save_population`, `do_test_best`, `say`, `show_menu`
- **Вызывают:** `main`

## Ветвь кода модуля

```
- run_menu
  - ask
  - do_evolve
    - describe_task
      - plural
    - ensure_session
      - adopt
      - load_progress
        - describe_loaded
          - say
        - load_json
          - read_text
        - outdated_state_path
        - replace_file
        - saved_shape
        - session_from_data
          - clean_params
          - population_from_data
            - tree_from_data
              - get_operation
              - parse_number
          - rng_from_data
      - new_progress
        - fresh_seed
        - new_session
          - random_individual_for
            - random_individual
              - random_tree
                - op_names
                - random_leaf
    - ensure_task
      - load_task
        - line_error
        - parse_line
          - parse_numbers
        - task_fingerprint
    - read_int
    - report_event
      - decimal_text
      - exact_hits
        - judge_individual
          - fit_on
          - judge_output
            - affine_fit
            - form_cost
            - output_judgement
          - output_values
            - evaluate
          - target_values
        - judging
          - exact_mode
      - exact_text
      - progress_line
        - number_text
        - size
          - children
      - save_progress
        - save_json
          - write_text
        - session_to_data
          - rng_to_data
          - tree_to_data
    - run_generations
      - emit
      - next_generation
        - make_child
          - choose_mode
          - crossover_individuals
            - crossover
              - all_paths
              - get_node
              - with_node
          - individual_depth
            - depth
          - mutate_individual
            - mutate
              - mutate_point
                - changed_node
                  - other_index
              - mutate_subtree
          - tournament_select
        - rank
          - individual_size
          - order_key
      - population_of
      - run_info
    - show_best
      - best_formulas
        - best_of
        - fitted_for
          - coefficients
      - individual_lines
        - output_text
          - argument_text
            - node_text
  - do_load_population
    - ask_path
      - resolve_path
    - describe_population
  - do_save_best
    - best_individual_lines
    - require_session
  - do_save_population
  - do_test_best
    - evaluate_individual
    - outputs_line
    - read_inputs
      - read_numbers
  - show_menu
```
