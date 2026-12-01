# core.task — Задача: чтение пар «входы | выходы» из текстового файла и проверка файла.

Файл: `core/task.py` (91 строк). Импортирует из core: `core.exact`.

## Функции (5)

### `line_error` — строка 14

- **Вход:** number — номер строки; message — что не так.
- **Выход:** DataError с готовым текстом (не выбрасывается сама).
- **Вызывает:** —
- **Вызывают:** `load_task`, `parse_line`, `parse_numbers`

### `parse_numbers` — строка 23

- **Вход:** text — числа через пробел (может быть пусто); number — номер строки для сообщения.
- **Выход:** список Fraction.
- **Исключение:** DataError с номером строки, если встретилось не число.
- **Вызывает:** `line_error`, `parse_number`
- **Вызывают:** `parse_line`

### `parse_line` — строка 36

- **Вход:** line — строка текста; number — её номер в файле.
- **Выход:** пара (входы, выходы) — два списка Fraction; None для пустой строки и комментария.
- **Исключение:** DataError с номером строки.
- **Вызывает:** `line_error`, `parse_numbers`
- **Вызывают:** `load_task`

### `task_fingerprint` — строка 52

- **Вход:** task — задача (поле fingerprint не используется).
- **Выход:** строка из 16 шестнадцатеричных цифр.
- **Вызывает:** —
- **Вызывают:** `load_task`

### `load_task` — строка 63

- **Вход:** path — путь к текстовому файлу (объект Path).
- **Выход:** задача: n_inputs, n_outputs, examples — список пар (входы, выходы), fingerprint.
- **Исключение:** DataError с описанием неполадки (в том числе если файла нет).
- **Вызывает:** `line_error`, `parse_line`, `read_text`, `task_fingerprint`
- **Вызывают:** `ensure_task`

## Ветвь кода модуля

```
- load_task
  - line_error
  - parse_line
    - parse_numbers
      - parse_number
  - read_text
  - task_fingerprint
```
