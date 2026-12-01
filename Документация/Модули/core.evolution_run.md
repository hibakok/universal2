# core.evolution_run — Цикл поколений: прогон заданного числа поколений с сообщениями о прогрессе и автосохранении.

Файл: `core/evolution_run.py` (69 строк). Импортирует из core: `core`, `core.evolution`.

## Функции (4)

### `population_of` — строка 14

- **Вход:** ranked — результат evolution.rank.
- **Выход:** список особей, лучшая первая.
- **Вызывает:** —
- **Вызывают:** `run_generations`

### `run_info` — строка 23

- **Вход:** session — состояние; done — сколько поколений пройдено в этом прогоне; nanoseconds — наносекунд от начала прогона; best — лучшая запись результата rank.
- **Выход:** словарь: generation — номер поколения; generations — пройдено в этом прогоне; nanoseconds — время; best — запись (ошибка, размер, особь).
- **Вызывает:** —
- **Вызывают:** `run_generations`

### `emit` — строка 33

- **Вход:** on_event — функция (событие, session, сведения) или None; event — имя события; session — состояние; info — результат run_info.
- **Выход:** —
- **Вызывает:** —
- **Вызывают:** `run_generations`

### `run_generations` — строка 43

- **Вход:** session — состояние (ключи task, params, population, generation); rng — генератор случайных чисел; count — сколько поколений прогнать; on_event — функция (событие, session, сведения) или None.
- **Выход:** сведения о прогоне (результат run_info для события "done").
- **Событие:** "autosave" — пора сохранять; "progress" — пора показать прогресс; "done" — прогон закончен. При прерывании (Ctrl+C) свежая популяция всё равно остаётся в session.
- **Вызывает:** `emit`, `exact_mode`, `fit_on`, `next_generation`, `population_of`, `rank`, `run_info`
- **Вызывают:** `do_evolve`

## Ветвь кода модуля

```
- run_generations
  - emit
  - exact_mode
  - fit_on
  - next_generation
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
  - population_of
  - run_info
```
