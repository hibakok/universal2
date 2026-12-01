"""Подготовка путей для тестов: добавляет корень репозитория и папку инструментов в sys.path.

Каждый файл тестов начинается со строки `import bootstrap`: так тесты находят и core, и инструменты
независимо от того, запущены они через run_tests.py или через python -m unittest.
"""

import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
ROOT = TOOLS.parent


def prepare():
    """Вносит корень репозитория и папку инструментов в sys.path (по одному разу).

    Вход:  —
    Выход: —
    """
    for folder in (ROOT, TOOLS):
        if str(folder) not in sys.path:
            sys.path.insert(0, str(folder))


prepare()
