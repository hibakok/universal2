# core.tree_text — Дерево и особь в виде текста для человека: экран и файл лучшей особи.

Файл: `core/tree_text.py` (62 строк). Импортирует из core: `core`, `core.fit`, `core.tree`.

## Функции (4)

### `node_text` — строка 9

- **Вход:** node — дерево.
- **Выход:** строка: "3", "x0", "(x0 + 2)"; операция с иным числом аргументов печатается как "имя(a, b, ...)".
- **Вызывает:** `argument_text`, `children`
- **Вызывают:** `argument_text`, `output_text`

### `argument_text` — строка 26

- **Вход:** node — дерево.
- **Выход:** строка, например "x0", "2", "(-1/2)", "(4/5)" или "(x0 + 1)".
- **Вызывает:** `node_text`
- **Вызывают:** `node_text`, `output_text`

### `output_text` — строка 38

- **Вход:** node — дерево выхода; pair — пара (множитель, сдвиг) Fraction от подбора (core/fit.py).
- **Выход:** строка, например "x0", "(x0 + 3)", "(3 * x0)", "((1/2) * (x0 + 5))", "(-1)".
- **Вызывает:** `argument_text`, `node_text`
- **Вызывают:** `individual_lines`

### `individual_lines` — строка 54

- **Вход:** individual — особь (список деревьев); fitted — пары (множитель, сдвиг) от individual.coefficients или None (формула как есть).
- **Выход:** список строк "Выход 0 = (x0 + 2)".
- **Вызывает:** `output_text`
- **Вызывают:** `best_individual_lines`, `show_best`

## Ветвь кода модуля

```
- individual_lines
  - output_text
    - argument_text
      - node_text
        - children
```
