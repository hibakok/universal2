# core.individual — Особь: выходы на данных входах, точная ошибка на задаче и размер.

Файл: `core/individual.py` (151 строк). Импортирует из core: `core`, `core.exact`, `core.fit`, `core.tree`.

## Функции (12)

### `output_values` — строка 19

- **Вход:** individual — особь; index — номер выхода; task — задача.
- **Выход:** список Fraction.
- **Вызывает:** `evaluate`
- **Вызывают:** `coefficients`, `judge_individual`

### `target_values` — строка 28

- **Вход:** task — задача; index — номер выхода.
- **Выход:** список Fraction.
- **Вызывает:** —
- **Вызывают:** `coefficients`, `judge_individual`

### `output_judgement` — строка 37

- **Вход:** values — числа формулы на примерах; targets — нужные числа той же длины; pair — пара (множитель, сдвиг).
- **Выход:** пара (Fraction — сумма модулей отклонений, целое — число несовпадений).
- **Вызывает:** —
- **Вызывают:** `judge_output`

### `form_cost` — строка 51

- **Вход:** plus — сумма модулей отклонений; misses — число несовпадений; mode — режим точных попаданий (evolution.exact_mode).
- **Выход:** в режиме 1 — пара (число несовпадений, сумма отклонений); иначе — сумма отклонений плюс число несовпадений.
- **Вызывает:** —
- **Вызывают:** `judge_output`

### `judge_output` — строка 60

- **Вход:** values — числа формулы на примерах; targets — нужные числа той же длины; fit_on — подбирать коэффициенты; mode — режим точных попаданий (0, 1 или 2).
- **Выход:** тройка (пара коэффициентов, сумма модулей отклонений, число несовпадений).
- **Вызывает:** `affine_fit`, `fit_on`, `form_cost`, `output_judgement`
- **Вызывают:** `coefficients`, `judge_individual`

### `coefficients` — строка 79

- **Вход:** individual — особь; task — задача; fit_on — подбирать коэффициенты; mode — режим точных попаданий (evolution.exact_mode).
- **Выход:** список пар Fraction, по одной на выход.
- **Вызывает:** `fit_on`, `judge_output`, `output_values`, `target_values`
- **Вызывают:** `fitted_for`

### `fitted_for` — строка 89

- **Вход:** individual — особь; task — задача; fit_on — True или False; mode — режим точных попаданий (evolution.exact_mode).
- **Выход:** список пар Fraction или None.
- **Вызывает:** `coefficients`, `fit_on`
- **Вызывают:** `best_formulas`

### `evaluate_individual` — строка 98

- **Вход:** individual — особь; inputs — список Fraction; fitted — пары (множитель, сдвиг) от coefficients или None (формула берётся как есть).
- **Выход:** список Fraction по одному на каждый выход.
- **Вызывает:** `evaluate`
- **Вызывают:** `do_test_best`

### `judge_individual` — строка 110

- **Вход:** individual — особь; task — задача; fit_on — True, чтобы судить формулу с подобранными коэффициентами; False — как есть; mode — режим точных попаданий (evolution.exact_mode).
- **Выход:** пара: Fraction — средняя абсолютная ошибка; целое — сколько сравниваемых чисел отличались от нужных.
- **Вызывает:** `fit_on`, `judge_output`, `output_values`, `target_values`
- **Вызывают:** `exact_hits`, `individual_error`, `rank`

### `individual_error` — строка 127

- **Вход:** individual — особь; task — задача; fit_on — True, чтобы судить формулу с подобранными коэффициентами; False — как есть.
- **Выход:** Fraction — сумма модулей отклонений, делённая на число сравниваемых чисел; ноль означает полное совпадение.
- **Вызывает:** `fit_on`, `judge_individual`
- **Вызывают:** — (вершина ветви)

### `individual_size` — строка 136

- **Вход:** individual — особь.
- **Выход:** целое число, не меньшее 1.
- **Вызывает:** `size`
- **Вызывают:** `rank`

### `individual_depth` — строка 145

- **Вход:** individual — особь.
- **Выход:** целое число, не меньшее 1.
- **Вызывает:** `depth`
- **Вызывают:** `make_child`

## Ветвь кода модуля

```
- fitted_for
  - coefficients
    - fit_on
    - judge_output
      - affine_fit
      - form_cost
      - output_judgement
    - output_values
      - evaluate
        - get_operation
    - target_values
- evaluate_individual
  - evaluate
    - get_operation
- individual_error
  - fit_on
  - judge_individual
    - judge_output
      - affine_fit
      - form_cost
      - output_judgement
    - output_values
      - evaluate
        - get_operation
    - target_values
- individual_size
  - size
    - children
- individual_depth
  - depth
    - children
```
