"""Файлы программы: атомарная запись текста и чтение-запись JSON.

Атомарная запись означает: сначала пишется временный файл, потом он подменяет основной.
Поэтому прерванное сохранение не может испортить уже сохранённое.
"""

import json
import os

from core.exact import DataError

FORMAT_VERSION = 1     # версия формата сохранений; менять при несовместимых изменениях


def write_text(path, text):
    """Записывает текст в файл атомарно (создавая нужные папки).

    Вход:  path — путь (объект Path); text — строка в кодировке UTF-8.
    Выход: —
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.tmp')
    temporary.write_text(text, encoding='utf-8')
    replace_file(temporary, path)


def replace_file(source, target):
    """Перемещает файл на новое место, заменяя целевой файл, если он уже есть.

    Вход:  source — путь перемещаемого файла (Path); target — путь, куда он должен попасть (Path).
    Выход: —
    """
    target.parent.mkdir(parents=True, exist_ok=True)
    os.replace(str(source), str(target))


def read_text(path):
    """Читает текст из файла.

    Вход:  path — путь (объект Path).
    Выход: строка.
    Исключение: DataError, если файла нет или он не читается.
    """
    try:
        return path.read_text(encoding='utf-8-sig')
    except OSError as error:
        raise DataError('не удалось прочитать файл ' + str(path) + ': ' + error.strerror) from None


def save_json(path, data):
    """Записывает данные (словари, списки, строки, числа) в файл JSON.

    Вход:  path — путь (объект Path); data — данные для json.dumps.
    Выход: —
    """
    write_text(path, json.dumps(data, ensure_ascii=False, indent=1))


def load_json(path):
    """Читает данные из файла JSON.

    Вход:  path — путь (объект Path).
    Выход: данные из файла (обычно словарь).
    Исключение: DataError, если файла нет или JSON в нём испорчен.
    """
    try:
        return json.loads(read_text(path))
    except ValueError as error:
        raise DataError('файл ' + str(path) + ' испорчен (это не JSON): ' + str(error)) from None
