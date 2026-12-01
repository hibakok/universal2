"""Запуск программы: сборка контекста, главное меню и понятное сообщение о непредвиденной ошибке.

Контекст — словарь со всем, что нужно меню:
    root        корень программы (папка с main.py), Path
    task_file   путь к файлу задачи, Path
    state_file  путь к файлу автосохранения прогресса, Path
    task        задача (словарь) или None, пока не загружена
    session     состояние эволюции или None
    rng         генератор случайных чисел состояния или None
    seed        целое число для воспроизводимого генератора или None
    read        функция (приглашение) -> строка
    write       функция (строка)
"""

import sys
import traceback
from pathlib import Path

from core import console, menu, paths

TITLE = 'Универсальная эволюционирующая программа'
PAUSE_FLAG = '--no-pause'     # аргумент командной строки: не ждать Enter перед закрытием


def build_context(root, task_override=None, seed=None, read=None, write=None):
    """Собирает контекст: все пути, каналы ввода-вывода и пустые места для задачи и состояния.

    Вход:  root — корень программы; task_override — путь к файлу задачи или None (тогда файл по умолчанию); seed — целое число или None; read — функция (приглашение) -> строка или None; write — функция (строка) или None.
    Выход: словарь-контекст (описание см. в начале модуля).
    """
    root = Path(root)
    return {
        'root': root,
        'task_file': paths.task_path(root, task_override),
        'state_file': paths.state_path(root),
        'task': None,
        'session': None,
        'rng': None,
        'seed': seed,
        'read': read or console.read_line,
        'write': write or console.write,
    }


def parse_arguments(arguments):
    """Разбирает аргументы командной строки.

    Вход:  arguments — список строк без имени скрипта; аргументы с «--» — флаги, первое слово — путь к файлу задачи.
    Выход: словарь: pause (делать ли паузу перед закрытием окна) и task_override (путь к файлу задачи или None).
    """
    flags = [argument for argument in arguments if argument.startswith('--')]
    words = [argument for argument in arguments if not argument.startswith('--')]
    return {'pause': PAUSE_FLAG not in flags, 'task_override': words[0] if words else None}


def warn_if_no_task_file(context):
    """Предупреждает, если файла задачи нет, и объясняет, как его создать.

    Вход:  context — контекст программы.
    Выход: —
    """
    if not context['task_file'].is_file():
        context['write']('Файл задачи не найден. Создайте его: ' + str(context['task_file']))
        context['write']('В каждой строке: входы через пробел, знак |, выходы через пробел. Пример: 1 2 | 3')


def main(root=None, task_override=None, seed=None, read=None, write=None):
    """Показывает заголовок и запускает главное меню.

    Вход:  root, task_override, seed, read, write — как в build_context; root = None означает папку main.py.
    Выход: —
    """
    context = build_context(root or paths.program_root(), task_override, seed, read, write)
    context['write'](TITLE)
    context['write']('Файл задачи: ' + str(context['task_file']))
    warn_if_no_task_file(context)
    menu.run_menu(context)


def start(arguments=None):
    """Точка входа для main.py: разбор аргументов, меню, сообщение об ошибке, пауза перед закрытием окна.

    Вход:  arguments — аргументы командной строки (по умолчанию sys.argv[1:]).
    Выход: —
    """
    options = parse_arguments(sys.argv[1:] if arguments is None else arguments)
    try:
        main(task_override=options['task_override'])
    except (KeyboardInterrupt, EOFError):
        print()
        print('Выход.')
    except Exception:
        print('Программа остановлена из-за непредвиденной ошибки. Текст для разработчика:')
        traceback.print_exc()
    if options['pause']:
        console.pause()
