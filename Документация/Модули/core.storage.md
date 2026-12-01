# core.storage — Файлы программы: атомарная запись текста и чтение-запись JSON.

Файл: `core/storage.py` (69 строк). Импортирует из core: `core.exact`.

## Функции (5)

### `write_text` — строка 15

- **Вход:** path — путь (объект Path); text — строка в кодировке UTF-8.
- **Выход:** —
- **Вызывает:** `replace_file`
- **Вызывают:** `do_save_best`, `save_json`

### `replace_file` — строка 27

- **Вход:** source — путь перемещаемого файла (Path); target — путь, куда он должен попасть (Path).
- **Выход:** —
- **Вызывает:** —
- **Вызывают:** `load_progress`, `write_text`

### `read_text` — строка 37

- **Вход:** path — путь (объект Path).
- **Выход:** строка.
- **Исключение:** DataError, если файла нет или он не читается.
- **Вызывает:** —
- **Вызывают:** `load_json`, `load_task`

### `save_json` — строка 50

- **Вход:** path — путь (объект Path); data — данные для json.dumps.
- **Выход:** —
- **Вызывает:** `write_text`
- **Вызывают:** `do_save_population`, `save_progress`

### `load_json` — строка 59

- **Вход:** path — путь (объект Path).
- **Выход:** данные из файла (обычно словарь).
- **Исключение:** DataError, если файла нет или JSON в нём испорчен.
- **Вызывает:** `read_text`
- **Вызывают:** `do_load_population`, `load_progress`

## Ветвь кода модуля

```
- save_json
  - write_text
    - replace_file
- load_json
  - read_text
```
