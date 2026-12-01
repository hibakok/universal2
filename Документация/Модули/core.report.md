# core.report — Тексты для человека: описание задачи, строка прогресса и содержимое файла лучшей особи.

Файл: `core/report.py` (104 строк). Импортирует из core: `core`, `core.exact`, `core.tree_text`.

## Функции (7)

### `plural` — строка 13

- **Вход:** count — целое число; forms — кортеж из трёх строк (для 1, для 2–4, для остальных).
- **Выход:** строка "count + форма", например "5 примеров".
- **Вызывает:** —
- **Вызывают:** `describe_population`, `describe_task`, `read_inputs`, `report_event`

### `describe_task` — строка 28

- **Вход:** task — задача.
- **Выход:** строка "2 входа, 1 выход, 5 примеров".
- **Вызывает:** `plural`
- **Вызывают:** `best_individual_lines`, `do_evolve`

### `exact_text` — строка 41

- **Вход:** hits — сколько чисел совпало точно; compared — сколько чисел сравнивалось.
- **Выход:** строка "5 из 9".
- **Вызывает:** —
- **Вызывают:** `do_save_best`, `report_event`, `show_best`

### `progress_line` — строка 50

- **Вход:** info — сведения run_info из core/evolution_run.py; accuracy — сколько чисел лучшая особь угадала точно (результат exact_text) или пустая строка, чтобы их не печатать.
- **Выход:** строка "Поколение 120 | точно: 3 из 9 | лучшая ошибка: 1/3 (это приблизительно 0.333333333333) | узлов: 9 | 0.012 с/поколение".
- **Вызывает:** `decimal_text`, `number_text`, `size`
- **Вызывают:** `report_event`

### `describe_population` — строка 64

- **Вход:** state — session (ключи population и generation).
- **Выход:** строка "60 особей, поколение 120".
- **Вызывает:** `plural`
- **Вызывают:** `do_load_population`, `do_save_population`

### `outputs_line` — строка 74

- **Вход:** values — список Fraction.
- **Выход:** строка "y0 = 5   y1 = 7/3 (это приблизительно 2.333333333333)".
- **Вызывает:** `number_text`
- **Вызывают:** `do_test_best`

### `best_individual_lines` — строка 83

- **Вход:** record — запись (ошибка, размер, особь) из результата rank; generation — номер поколения; task — задача; fitted — коэффициенты формул (результат individual.coefficients) или None; accuracy — сколько чисел особь угадала точно (результат exact_text) или пустая строка, чтобы их не печатать.
- **Выход:** список строк.
- **Вызывает:** `describe_task`, `individual_lines`, `number_text`, `size`
- **Вызывают:** `do_save_best`

## Ветвь кода модуля

```
- exact_text
- progress_line
  - decimal_text
  - number_text
  - size
    - children
- describe_population
  - plural
- outputs_line
  - number_text
    - decimal_text
- best_individual_lines
  - describe_task
    - plural
  - individual_lines
    - output_text
      - argument_text
        - node_text
          - children
  - number_text
    - decimal_text
  - size
```
