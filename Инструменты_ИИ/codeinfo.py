"""Разбор исходников программы (ast): функции, их описания, вызовы, импорты, размеры файлов.

Единственный источник сведений о структуре кода: отсюда берут данные генератор карточек и проверки.
"""

import ast
import re
import sys
from pathlib import Path

CORE = Path('core')                      # папка с кодом программы
ENTRY = Path('main.py')                  # файл запуска двойным кликом
TOOLS = Path('Инструменты_ИИ')           # инструменты ИИ (не часть программы)
DOCS = Path('Документация')              # документация
GENERATED_DOCS = DOCS / 'Модули'         # генерируемые карточки методов
MAX_LINES = 500                          # предел строк в одном файле
REQUIRED_SECTIONS = ('Вход', 'Выход')
IGNORED_DIRS = {'.git', '__pycache__', 'сохранения'}   # не считаются файлами репозитория
IGNORED_FILES = {Path('лучшая_особь.txt'), Path('популяция.json')}   # файлы, которые программа пишет по умолчанию
LADDER = Path('данные') / 'задачи'          # лестница задач: от решённых к ещё не решённым
LABEL = re.compile(r'^([А-ЯЁA-Za-z][А-Яа-яЁёA-Za-z-]*):')   # раздел — одно слово и двоеточие в начале строки


def section_label(line):
    """Имя раздела в строке описания, если строка начинается с «Имя:».

    Вход:  line — строка без краевых пробелов.
    Выход: строка-имя раздела (например "Вход") или пустая строка.
    """
    match = LABEL.match(line)
    return match.group(1) if match else ''


def split_doc(text):
    """Раскладывает описание функции на разделы по строкам вида «Имя:».

    Вход:  text — текст docstring или None.
    Выход: словарь «имя раздела -> текст»; текст до первого раздела лежит в разделе «Функция».
    """
    sections = {'Функция': []}
    current = 'Функция'
    for raw in (text or '').splitlines():
        line = raw.strip()
        label = section_label(line)
        if label:
            current = label
            sections.setdefault(label, [])
            line = line[len(label) + 1:].strip()
        if line:
            sections[current].append(line)
    return {name: ' '.join(parts) for name, parts in sections.items()}


def scan_function(node):
    """Сведения о функции: имя, строка, разделы описания, имена, которые в ней встречаются.

    Вход:  node — узел ast.FunctionDef.
    Выход: словарь: name, lineno, doc (результат split_doc), names (множество имён).
    """
    names = set()
    for inner in ast.walk(node):
        if isinstance(inner, ast.Name):
            names.add(inner.id)
        elif isinstance(inner, ast.Attribute):
            names.add(inner.attr)
    return {'name': node.name, 'lineno': node.lineno,
            'doc': split_doc(ast.get_docstring(node)), 'names': names}


def imported_names(node):
    """Полные имена, которые импортирует один узел import / from-import.

    Вход:  node — узел ast.Import или ast.ImportFrom.
    Выход: список строк, например ["core.exact", "core.exact.DataError"].
    """
    if isinstance(node, ast.Import):
        return [alias.name for alias in node.names]
    if isinstance(node, ast.ImportFrom) and node.module and not node.level:
        names = [node.module]
        names += [node.module + '.' + alias.name for alias in node.names]
        return names
    return []


def scan_module(path, root):
    """Сведения об одном модуле: описание, функции, классы, импорты, число строк.

    Вход:  path — путь к файлу .py; root — корень репозитория.
    Выход: словарь: file (путь от корня), module (имя через точки), doc, functions, classes, imports, lines.
    """
    text = path.read_text(encoding='utf-8')
    tree = ast.parse(text)
    imports = set()
    for node in ast.walk(tree):
        imports.update(imported_names(node))
    return {
        'file': path.relative_to(root).as_posix(),
        'module': module_name(path, root),
        'doc': (ast.get_docstring(tree) or '').strip().split('\n')[0],
        'functions': [scan_function(node) for node in tree.body if isinstance(node, ast.FunctionDef)],
        'classes': [node.name for node in tree.body if isinstance(node, ast.ClassDef)],
        'imports': imports,
        'lines': len(text.splitlines()),
    }


def module_name(path, root):
    """Имя модуля через точки по пути к файлу: core/tree.py -> core.tree.

    Вход:  path — путь к файлу .py; root — корень репозитория.
    Выход: строка.
    """
    parts = list(path.relative_to(root).with_suffix('').parts)
    if parts[-1] == '__init__':
        parts = parts[:-1]
    return '.'.join(parts)


def scan_core(root):
    """Сведения обо всех модулях core, по порядку имён.

    Вход:  root — корень репозитория.
    Выход: список словарей (результат scan_module).
    """
    files = sorted((root / CORE).rglob('*.py'))
    return [scan_module(path, root) for path in files]


def function_index(modules):
    """Индекс функций: имя -> (модуль, функция).

    Вход:  modules — результат scan_core.
    Выход: словарь.
    """
    index = {}
    for module in modules:
        for function in module['functions']:
            index[function['name']] = (module, function)
    return index


def duplicate_names(modules):
    """Имена функций, определённых в core больше одного раза.

    Вход:  modules — результат scan_core.
    Выход: отсортированный список имён.
    """
    seen = {}
    for module in modules:
        for function in module['functions']:
            seen.setdefault(function['name'], []).append(module['file'])
    return sorted(name for name, files in seen.items() if len(files) > 1)


def called_by(function, index):
    """Имена функций программы, вызываемых внутри данной функции.

    Вход:  function — словарь из scan_function; index — результат function_index.
    Выход: отсортированный список имён без повторов и без самой функции.
    """
    return sorted(name for name in index if name != function['name'] and name in function['names'])


def callers_of(name, modules, index):
    """Имена функций программы, из которых вызывается данная функция.

    Вход:  name — имя функции; modules — результат scan_core; index — результат function_index.
    Выход: отсортированный список имён.
    """
    found = set()
    for module in modules:
        for function in module['functions']:
            if function['name'] != name and name in function['names']:
                found.add(function['name'])
    return sorted(found)


def root_functions(modules, index):
    """Функции, которые никто внутри core не вызывает: вершины ветвей кода.

    Вход:  modules — результат scan_core; index — результат function_index.
    Выход: список словарей-функций.
    """
    called = set()
    for module in modules:
        for function in module['functions']:
            called.update(called_by(function, index))
    return [function for module in modules for function in module['functions']
            if function['name'] not in called]


def call_tree_lines(name, index, depth=0, visited=None):
    """Строки ветви кода: функция и все функции, которые она вызывает (рекурсивно).

    Вход:  name — имя функции-вершины; index — результат function_index; depth — текущий уровень (для отступа); visited — уже показанные имена (защита от зацикливания).
    Выход: список строк с отступами.
    """
    visited = set() if visited is None else visited
    lines = ['  ' * depth + '- ' + name]
    visited.add(name)
    for child in called_by(index[name][1], index):
        if child not in visited:
            lines.extend(call_tree_lines(child, index, depth + 1, visited))
    return lines


def repo_files(root):
    """Все файлы репозитория, кроме служебных, временных и результатов работы программы.

    Вход:  root — корень репозитория.
    Выход: список путей Path, отсортированный.
    """
    files = []
    for path in sorted(root.rglob('*')):
        relative = path.relative_to(root)
        if not path.is_file():
            continue
        if relative in IGNORED_FILES or set(relative.parts) & IGNORED_DIRS or path.suffix in ('.pyc', '.tmp'):
            continue
        files.append(relative)
    return files


def python_files(root):
    """Файлы .py, которые обязаны подчиняться правилам: core, main.py и Инструменты_ИИ.

    Вход:  root — корень репозитория.
    Выход: список путей Path относительно корня.
    """
    return [path for path in repo_files(root)
            if path.suffix == '.py' and (path.parts[0] in (CORE.parts[0], TOOLS.parts[0]) or path == ENTRY)]
