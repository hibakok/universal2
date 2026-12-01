"""Генератор карточек методов: описания функций берутся из их docstring, поэтому документация не устаревает.

Запуск: python Инструменты_ИИ/build_docs.py   (переписывает папку Документация/Модули)
Проверка актуальности есть в наборе тестов: карточки в репозитории должны совпадать с freshly сгенерированными.
"""

import sys
from pathlib import Path

import codeinfo

INDEX_NAME = 'README.md'
FUNCTIONS_PAGE = '_Указатель_функций.md'


def function_card(function, module, index, modules):
    """Карточка одной функции: назначение, вход, выход, прочие разделы, связи с другими функциями.

    Вход:  function — словарь функции; module — словарь модуля; index — результат codeinfo.function_index; modules — результат codeinfo.scan_core.
    Выход: список строк Markdown.
    """
    lines = ['### `' + function['name'] + '` — строка ' + str(function['lineno']), '']
    for name, text in function['doc'].items():
        if name != 'Функция':
            lines.append('- **' + name + ':** ' + text)
    calls = codeinfo.called_by(function, index)
    callers = codeinfo.callers_of(function['name'], modules, index)
    lines.append('- **Вызывает:** ' + (', '.join('`' + name + '`' for name in calls) or '—'))
    lines.append('- **Вызывают:** ' + (', '.join('`' + name + '`' for name in callers) or '— (вершина ветви)'))
    return lines + ['']


def module_branch(module, index):
    """Ветвь кода внутри модуля: какие функции модуля кем вызываются.

    Вход:  module — словарь модуля; index — результат codeinfo.function_index.
    Выход: список строк с отступами (дерево вызовов).
    """
    own = [function['name'] for function in module['functions']]
    inner = set()
    for function in module['functions']:
        inner.update(name for name in codeinfo.called_by(function, index) if name in own)
    lines = []
    for function in module['functions']:
        if function['name'] not in inner:
            lines.extend(codeinfo.call_tree_lines(function['name'], index))
    return lines


def module_page(module, modules, index):
    """Страница модуля: назначение, функции с карточками, дерево вызовов внутри модуля.

    Вход:  module — словарь модуля; modules — результат codeinfo.scan_core; index — результат codeinfo.function_index.
    Выход: список строк Markdown.
    """
    own = module['module']
    known = {other['module'] for other in modules}
    imports = sorted({name for name in module['imports'] if name in known and name != own})
    lines = ['# ' + own + ' — ' + module['doc'], '',
             'Файл: `' + module['file'] + '` (' + str(module['lines']) + ' строк). '
             'Импортирует из core: ' + (', '.join('`' + name + '`' for name in imports) or 'ничего') + '.', '']
    if module['classes']:
        lines += ['Классы: ' + ', '.join('`' + name + '`' for name in module['classes']) + '.', '']
    lines += ['## Функции (' + str(len(module['functions'])) + ')', '']
    for function in module['functions']:
        lines += function_card(function, module, index, modules)
    lines += ['## Ветвь кода модуля', '', '```'] + module_branch(module, index) + ['```', '']
    return lines


def index_page(modules):
    """Оглавление: назначение карточек и таблица модулей.

    Вход:  modules — результат codeinfo.scan_core.
    Выход: список строк Markdown.
    """
    lines = ['# Методы программы (карточки)', '',
             'Каждый метод описан в карточке своего модуля: вход, выход, что делает, кого вызывает и кто вызывает его.',
             'Страницы генерируются из docstring командой `python Инструменты_ИИ/build_docs.py`; править их вручную нельзя.',
             'Имена функций и деревья вызовов — в [Указателе функций](' + FUNCTIONS_PAGE + ').', '',
             '## Модули', '', '| Модуль | Файл | Назначение | Функций |', '| --- | --- | --- | --- |']
    for module in modules:
        page = module['module'] + '.md'
        lines.append('| [' + module['module'] + '](' + page + ') | `' + module['file'] + '` | ' + module['doc']
                     + ' | ' + str(len(module['functions'])) + ' |')
    return lines + ['']


def functions_page(modules, index):
    """Указатель функций: алфавитный список и ветви кода всего core.

    Вход:  modules — результат codeinfo.scan_core; index — результат codeinfo.function_index.
    Выход: список строк Markdown.
    """
    lines = ['# Указатель функций и ветви кода', '',
             '## Алфавитный указатель', '',
             'Имена функций в core уникальны: найдите имя поиском — и попадёте в единственное место.', '']
    for name in sorted(index):
        module, function = index[name]
        lines.append('- `' + name + '` — [' + module['module'] + '](' + module['module'] + '.md), строка '
                     + str(function['lineno']))
    lines += ['', '## Ветви кода', '',
              'Вершина ветви — функция, которую никто внутри core не вызывает (её вызывает меню, main.py или код модуля).',
              'Ниже — все функции, которые она вызывает, и так до самых простых.', '', '```']
    for function in codeinfo.root_functions(modules, index):
        lines.extend(codeinfo.call_tree_lines(function['name'], index))
    return lines + ['```', '']


def render_all(root):
    """Все страницы карточек: путь относительно корня репозитория -> текст.

    Вход:  root — корень репозитория.
    Выход: словарь Path -> строка.
    """
    modules = codeinfo.scan_core(root)
    index = codeinfo.function_index(modules)
    pages = {codeinfo.GENERATED_DOCS / INDEX_NAME: '\n'.join(index_page(modules)),
             codeinfo.GENERATED_DOCS / FUNCTIONS_PAGE: '\n'.join(functions_page(modules, index))}
    for module in modules:
        pages[codeinfo.GENERATED_DOCS / (module['module'] + '.md')] = '\n'.join(module_page(module, modules, index))
    return pages


def write_docs(root):
    """Записывает страницы карточек в репозиторий и удаляет устаревшие; возвращает число записанных страниц.

    Вход:  root — корень репозитория.
    Выход: целое число.
    """
    pages = render_all(root)
    for relative, text in pages.items():
        (root / relative).write_text(text, encoding='utf-8')
    folder = root / codeinfo.GENERATED_DOCS
    for path in folder.glob('*.md'):
        if path.relative_to(root) not in pages:
            path.unlink()
    return len(pages)


def stale_pages(root):
    """Страницы карточек, которые отличаются от сгенерированных (устарели), и отсутствующие страницы.

    Вход:  root — корень репозитория.
    Выход: список путей строк.
    """
    stale = []
    for relative, text in render_all(root).items():
        path = root / relative
        if not path.is_file() or path.read_text(encoding='utf-8') != text:
            stale.append(relative.as_posix())
    return stale


def main():
    """Запуск из командной строки: перезаписать карточки и сообщить, сколько их.

    Вход:  — (корень репозитория — на два уровня выше этой папки).
    Выход: —
    """
    root = Path(__file__).resolve().parent.parent
    print('Записано страниц карточек: ' + str(write_docs(root)))


if __name__ == '__main__':
    main()
