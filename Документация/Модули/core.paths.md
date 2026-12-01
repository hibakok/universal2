# core.paths — Все пути программы отсчитываются от папки, где лежит main.py.

Файл: `core/paths.py` (60 строк). Импортирует из core: ничего.

## Функции (5)

### `program_root` — строка 15

- **Вход:** —
- **Выход:** Path.
- **Вызывает:** —
- **Вызывают:** `main`

### `task_path` — строка 24

- **Вход:** root — корень программы (Path); override — путь из командной строки или None.
- **Выход:** Path.
- **Вызывает:** `resolve_path`
- **Вызывают:** `build_context`

### `state_path` — строка 35

- **Вход:** root — корень программы (Path).
- **Выход:** Path.
- **Вызывает:** —
- **Вызывают:** `build_context`

### `outdated_state_path` — строка 44

- **Вход:** root — корень программы (Path).
- **Выход:** Path.
- **Вызывает:** —
- **Вызывают:** `load_progress`

### `resolve_path` — строка 53

- **Вход:** root — корень программы (Path); name — имя файла, введённое пользователем.
- **Выход:** Path.
- **Вызывает:** —
- **Вызывают:** `ask_path`, `task_path`

## Ветвь кода модуля

```
- program_root
- task_path
  - resolve_path
- state_path
- outdated_state_path
```
