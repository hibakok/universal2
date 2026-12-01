"""Правила устройства репозитория. Каждая проверка — маленькая функция, возвращающая список неполадок.

Список неполадок пуст — значит, правила соблюдены. Этими же функциями пользуется набор тестов.
"""

import ast
import sys
from fractions import Fraction

import codeinfo


def where(module, function):
    """Начало сообщения о неполадке: файл, строка и имя функции.

    Вход:  module — словарь модуля; function — словарь функции.
    Выход: строка "core/tree.py:23 (children): ".
    """
    return module['file'] + ':' + str(function['lineno']) + ' (' + function['name'] + '): '


def problems_docs(modules):
    """У каждого модуля есть описание, у каждой функции — разделы «Функция», «Вход» и «Выход».

    Вход:  modules — результат codeinfo.scan_core.
    Выход: список строк-неполадок.
    """
    found = []
    for module in modules:
        if not module['doc']:
            found.append(module['file'] + ': у модуля нет описания (строка в самом начале файла)')
        for function in module['functions']:
            for name in ('Функция',) + codeinfo.REQUIRED_SECTIONS:
                if not function['doc'].get(name):
                    found.append(where(module, function) + 'не заполнен раздел «' + name + '»')
    return found


def problems_duplicates(modules):
    """Имена функций в core уникальны: имя можно найти поиском, и оно однозначно.

    Вход:  modules — результат codeinfo.scan_core.
    Выход: список строк-неполадок.
    """
    return ['имя функции повторяется в core: ' + name for name in codeinfo.duplicate_names(modules)]


def module_dependencies(modules):
    """Зависимости модулей core друг от друга: имя модуля -> множество импортируемых им модулей core.

    Вход:  modules — результат codeinfo.scan_core.
    Выход: словарь множеств.
    """
    known = {module['module'] for module in modules}
    return {module['module']: {name for name in module['imports'] if name in known and name != module['module']}
            for module in modules}


def find_cycle(dependencies):
    """Первый найденный цикл импортов (a -> b -> a) или None.

    Вход:  dependencies — результат module_dependencies.
    Выход: список имён модулей, замыкающий цикл, или None.
    """
    visited = set()

    def walk(node, stack):
        if node in stack:
            return stack[stack.index(node):] + [node]
        if node in visited:
            return None
        for child in sorted(dependencies.get(node, ())):
            found = walk(child, stack + [node])
            if found:
                return found
        visited.add(node)
        return None

    for node in sorted(dependencies):
        found = walk(node, [])
        if found:
            return found
    return None


def problems_imports(modules):
    """Core импортирует только стандартную библиотеку Python и сам core; циклов импортов нет.

    Вход:  modules — результат codeinfo.scan_core.
    Выход: список строк-неполадок.
    """
    found = []
    stdlib = getattr(sys, 'stdlib_module_names', None)
    if stdlib is not None:
        for module in modules:
            for name in sorted(module['imports']):
                top = name.split('.')[0]
                if top != 'core' and top not in stdlib:
                    found.append(module['file'] + ': импортируется не стандартная библиотека и не core: ' + name)
    cycle = find_cycle(module_dependencies(modules))
    if cycle:
        found.append('цикл импортов в core: ' + ' -> '.join(cycle))
    return found


def problems_floats(root):
    """В core и в main.py нет чисел с плавающей точкой и вызовов float(): все числа точные.

    Вход:  root — корень репозитория.
    Выход: список строк-неполадок.
    """
    found = []
    files = [path for path in codeinfo.python_files(root) if path.parts[0] == 'core' or path == codeinfo.ENTRY]
    for path in files:
        tree = ast.parse((root / path).read_text(encoding='utf-8'))
        for node in ast.walk(tree):
            is_float = isinstance(node, ast.Constant) and type(node.value) is float
            is_call = (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                       and node.func.id == 'float')
            if is_float or is_call:
                found.append(path.as_posix() + ':' + str(node.lineno) + ': число с плавающей точкой')
    return found


CONSOLE_SAFE = (set(chr(code) for code in range(32, 127)) | set('\n\t') |
                set('АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдеёжзийклмнопрстуфхцчшщъыьэюя«»—–…'))   # все есть в cp1251 и cp866


def unexpected_characters(text):
    """Символы текста, которых не переживёт консоль Windows с русской кодировкой.

    Вход:  text — любая строка (напечатанный программой текст или строковая константа).
    Выход: отсортированная строка из опасных символов; пустая, если текст безопасен.
    """
    return ''.join(sorted({char for char in text if char not in CONSOLE_SAFE}))


def problems_console_charset(root):
    """Все строки в core и main.py состоят из символов, безопасных для консоли Windows.

    Вход:  root — корень репозитория.
    Выход: список строк-неполадок.
    """
    found = []
    for path in codeinfo.python_files(root):
        if path.parts[0] != 'core' and path != codeinfo.ENTRY:
            continue
        for node in ast.walk(ast.parse((root / path).read_text(encoding='utf-8'))):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                bad = unexpected_characters(node.value)
                if bad:
                    found.append(path.as_posix() + ':' + str(node.lineno) + ': опасные для консоли символы: ' + bad)
    return found


def problems_size(root):
    """Ни один файл .py и .md не длиннее codeinfo.MAX_LINES строк.

    Вход:  root — корень репозитория.
    Выход: список строк-неполадок.
    """
    found = []
    for path in codeinfo.repo_files(root):
        if path.suffix not in ('.py', '.md'):
            continue
        lines = len((root / path).read_text(encoding='utf-8').splitlines())
        if lines > codeinfo.MAX_LINES:
            found.append(path.as_posix() + ': ' + str(lines) + ' строк, предел ' + str(codeinfo.MAX_LINES))
    return found


def problems_syntax(root):
    """Все файлы .py разбираются грамматикой Python 3.8: программа запускается и на старых версиях.

    Вход:  root — корень репозитория.
    Выход: список строк-неполадок.
    """
    found = []
    for path in codeinfo.python_files(root):
        try:
            ast.parse((root / path).read_text(encoding='utf-8'), filename=str(path), feature_version=(3, 8))
        except SyntaxError as error:
            found.append(path.as_posix() + ':' + str(error.lineno) + ': конструкция новее Python 3.8: ' + error.msg)
    return found


LADDER_EXPECTATIONS = ('решается', 'пока не решается')
EXPECTATION_LINE = '# ожидание:'
FLOAT_TRACE = 10 ** 9          # знаменатель больше этого бывает только у чисел, прошедших через float


def float_traces(path):
    """Числа файла задачи, получившиеся из чисел с плавающей точкой: у них огромный знаменатель.

    Такого в задачах быть не должно: примеры должны быть точными, иначе программа ищет формулу для «мусора»
    от округления и не может найти её точно (так однажды потерялась решаемая задача лестницы).

    Вход:  path — путь к файлу задачи.
    Выход: список сообщений "строка N: число ..."; непохожее на число слово пропускается (о нём сообщает программа).
    """
    found = []
    for number, line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(), 1):
        text = line.strip()
        if not text or text.startswith('#'):
            continue
        for word in text.replace('|', ' ').split():
            try:
                value = Fraction(word)
            except (ValueError, ZeroDivisionError):
                continue
            if value.denominator > FLOAT_TRACE:
                found.append('строка ' + str(number) + ': число ' + word + ' — след числа с плавающей точкой')
    return found


def expectation_of(path):
    """Ожидание, записанное в файле задачи лестницы строкой «# ожидание: ...».

    Вход:  path — путь к файлу задачи.
    Выход: текст после двоеточия маленькими буквами без краевых пробелов; пустая строка, если строки нет.
    """
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        if line.startswith(EXPECTATION_LINE):
            return line[len(EXPECTATION_LINE):].strip().lower()
    return ''


def problems_ladder(root):
    """В каждом файле лестницы задач (данные/задачи) записано ожидание и нет чисел, прошедших через float.

    Вход:  root — корень репозитория.
    Выход: список строк-неполадок.
    """
    files = sorted((root / codeinfo.LADDER).glob('*.txt'))
    if not files:
        return [codeinfo.LADDER.as_posix() + ': нет ни одного файла задачи']
    found = []
    for path in files:
        name = path.relative_to(root).as_posix()
        if expectation_of(path) not in LADDER_EXPECTATIONS:
            found.append(name + ': нужна строка «# ожидание: ' + LADDER_EXPECTATIONS[0] +
                         '» или «# ожидание: ' + LADDER_EXPECTATIONS[1] + '»')
        found.extend(name + ': ' + message for message in float_traces(path))
    return found


def find_problems(root):
    """Все неполадки против правил репозитория.

    Вход:  root — корень репозитория.
    Выход: список строк-неполадок (пустой, если всё в порядке).
    """
    modules = codeinfo.scan_core(root)
    found = []
    for check in (problems_docs, problems_duplicates, problems_imports):
        found.extend(check(modules))
    for check in (problems_floats, problems_console_charset, problems_size, problems_syntax, problems_ladder):
        found.extend(check(root))
    return found
