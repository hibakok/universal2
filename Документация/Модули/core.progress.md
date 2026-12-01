# core.progress — Прогресс эволюции: взять сохранённый, начать новый, сохранить текущий и рассказать о лучшей особи.

Файл: `core/progress.py` (200 строк). Импортирует из core: `core`, `core.evolution`, `core.exact`, `core.individual`, `core.paths`, `core.report`, `core.session`, `core.storage`, `core.tree_text`.

## Функции (14)

### `say` — строка 13

- **Вход:** context — контекст программы; text — строка.
- **Выход:** —
- **Вызывает:** —
- **Вызывают:** `describe_loaded`, `do_evolve`, `do_load_population`, `do_save_best`, `do_save_population`, `do_test_best`, `ensure_task`, `load_progress`, `new_progress`, `read_inputs`, `report_event`, `require_session`, `run_menu`, `save_progress`, `show_best`, `show_menu`

### `fresh_seed` — строка 22

- **Вход:** —
- **Выход:** целое число.
- **Вызывает:** —
- **Вызывают:** `new_progress`

### `adopt` — строка 31

- **Вход:** context — контекст программы; loaded — пара (session, rng).
- **Выход:** session.
- **Вызывает:** —
- **Вызывают:** `do_load_population`, `ensure_session`, `require_session`

### `describe_loaded` — строка 41

- **Вход:** context — контекст программы (с задачей); data — данные сохранения.
- **Выход:** —
- **Вызывает:** `say`
- **Вызывают:** `load_progress`

### `load_progress` — строка 53

- **Вход:** context — контекст программы; в нём уже должна быть задача (ключ task).
- **Выход:** пара (session, rng) или None, если сохранения нет или оно не подходит; о каждом решении сообщает пользователю.
- **Вызывает:** `describe_loaded`, `load_json`, `outdated_state_path`, `replace_file`, `saved_shape`, `say`, `session_from_data`
- **Вызывают:** `ensure_session`, `require_session`

### `new_progress` — строка 83

- **Вход:** context — контекст с задачей; ключ seed (целое число или None) задаёт генератор для воспроизводимых прогонов.
- **Выход:** пара (session, rng).
- **Вызывает:** `fresh_seed`, `new_session`, `say`
- **Вызывают:** `ensure_session`

### `ensure_session` — строка 95

- **Вход:** context — контекст с задачей.
- **Выход:** session.
- **Вызывает:** `adopt`, `load_progress`, `new_progress`
- **Вызывают:** `do_evolve`

### `require_session` — строка 109

- **Вход:** context — контекст с задачей.
- **Выход:** session или None, если состояния нет (тогда пользователю сказано, что сначала нужна эволюция).
- **Вызывает:** `adopt`, `load_progress`, `say`
- **Вызывают:** `do_save_best`, `do_save_population`, `do_test_best`

### `save_progress` — строка 124

- **Вход:** context — контекст с заполненными session и rng.
- **Выход:** True, если удалось; False (с сообщением), если состояния ещё нет или записать файл не получилось.
- **Вызывает:** `save_json`, `say`, `session_to_data`
- **Вызывают:** `do_evolve`, `report_event`

### `best_formulas` — строка 141

- **Вход:** context — контекст с заполненным session.
- **Выход:** пара (запись (ошибка, размер, особь), коэффициенты — результат individual.coefficients — или None, если подбор выключен).
- **Вызывает:** `best_of`, `fitted_for`, `judging`
- **Вызывают:** `do_save_best`, `do_test_best`, `show_best`

### `judging` — строка 152

- **Вход:** state — session (ключ params).
- **Выход:** пара (True или False, целое 0, 1 или 2).
- **Вызывает:** `exact_mode`, `fit_on`
- **Вызывают:** `best_formulas`, `exact_hits`

### `exact_hits` — строка 161

- **Вход:** state — session (ключи task и params); record — запись (ошибка, размер, особь).
- **Выход:** пара целых чисел (угадано точно, всего).
- **Вызывает:** `judge_individual`, `judging`
- **Вызывают:** `do_save_best`, `report_event`, `show_best`

### `show_best` — строка 172

- **Вход:** context — контекст с session.
- **Выход:** —
- **Вызывает:** `best_formulas`, `exact_hits`, `exact_text`, `individual_lines`, `number_text`, `say`
- **Вызывают:** `do_evolve`, `do_load_population`

### `report_event` — строка 187

- **Вход:** context — контекст; event — имя события ("autosave", "progress" или "done"); state — состояние; info — сведения прогона (см. evolution_run.run_info).
- **Выход:** —
- **Вызывает:** `decimal_text`, `exact_hits`, `exact_text`, `plural`, `progress_line`, `save_progress`, `say`
- **Вызывают:** `do_evolve`

## Ветвь кода модуля

```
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
- require_session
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
- show_best
  - best_formulas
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
    - fitted_for
      - coefficients
    - judging
  - exact_hits
  - exact_text
  - individual_lines
    - output_text
      - argument_text
        - node_text
  - number_text
    - decimal_text
  - say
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
          - get_operation
      - target_values
    - judging
      - exact_mode
  - exact_text
  - plural
  - progress_line
    - number_text
    - size
      - children
  - save_progress
    - save_json
      - write_text
        - replace_file
    - say
    - session_to_data
      - rng_to_data
      - tree_to_data
```
