#!/usr/bin/env python3
"""Запуск программы двойным кликом. Сам ничего не делает, кроме вызова core.app.start().

Необязательные аргументы командной строки:
    путь_к_файлу_задачи   вместо данные/задача.txt
    --no-pause            не ждать Enter перед закрытием (удобно для тестов)
"""

import sys
from pathlib import Path

# Программа находит свои модули независимо от того, из какой папки её запустили.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from core import app

if __name__ == '__main__':
    app.start()
