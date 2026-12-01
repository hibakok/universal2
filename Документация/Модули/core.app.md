# core.app — Запуск программы: сборка контекста, главное меню и понятное сообщение о непредвиденной ошибке.

Файл: `core/app.py` (96 строк). Импортирует из core: `core`, `core.console`, `core.menu`, `core.paths`.

## Функции (5)

### `build_context` — строка 25

- **Вход:** root — корень программы; task_override — путь к файлу задачи или None (тогда файл по умолчанию); seed — целое число или None; read — функция (приглашение) -> строка или None; write — функция (строка) или None.
- **Выход:** словарь-контекст (описание см. в начале модуля).
- **Вызывает:** `read_line`, `state_path`, `task_path`, `write`
- **Вызывают:** `main`

### `parse_arguments` — строка 45

- **Вход:** arguments — список строк без имени скрипта; аргументы с «--» — флаги, первое слово — путь к файлу задачи.
- **Выход:** словарь: pause (делать ли паузу перед закрытием окна) и task_override (путь к файлу задачи или None).
- **Вызывает:** —
- **Вызывают:** `start`

### `warn_if_no_task_file` — строка 56

- **Вход:** context — контекст программы.
- **Выход:** —
- **Вызывает:** —
- **Вызывают:** `main`

### `main` — строка 67

- **Вход:** root, task_override, seed, read, write — как в build_context; root = None означает папку main.py.
- **Выход:** —
- **Вызывает:** `build_context`, `program_root`, `run_menu`, `warn_if_no_task_file`, `write`
- **Вызывают:** `start`

### `start` — строка 80

- **Вход:** arguments — аргументы командной строки (по умолчанию sys.argv[1:]).
- **Выход:** —
- **Вызывает:** `main`, `parse_arguments`, `pause`
- **Вызывают:** — (вершина ветви)

## Ветвь кода модуля

```
- start
  - main
    - build_context
      - read_line
      - state_path
      - task_path
        - resolve_path
      - write
    - program_root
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
    - warn_if_no_task_file
  - parse_arguments
  - pause
```
