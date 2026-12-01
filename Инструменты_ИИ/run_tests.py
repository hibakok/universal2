"""Запуск тестов: быстрых (по умолчанию) и, с ключом --deep, ещё и глубоких (для CI на GitHub).

    python Инструменты_ИИ/run_tests.py          быстрые тесты — обязательны перед сдачей каждого шага
    python Инструменты_ИИ/run_tests.py --deep   быстрые + глубокие (дольше; их гоняет CI)

Файлы тестов лежат в папке tests/: test_*.py — быстрые, deep_*.py — глубокие.
Быстрые тесты обязаны укладываться в бюджет времени: если они стали медленными, запуск заканчивается ошибкой.
"""

import sys
import time
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
TESTS = TOOLS / 'tests'
FAST_BUDGET_SECONDS = 20     # быстрые тесты медленнее — это ошибка, которую нужно исправить
WARN_SECONDS = 8             # медленнее — предупреждение


def run_pattern(pattern):
    """Запускает все тесты из файлов с данным шаблоном имени и возвращает (успех, секунды).

    Вход:  pattern — шаблон имени файла, например "test_*.py".
    Выход: кортеж (все ли тесты прошли, целое число секунд).
    """
    suite = unittest.defaultTestLoader.discover(str(TESTS), pattern=pattern, top_level_dir=str(TESTS))
    started = time.perf_counter_ns()
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    seconds = (time.perf_counter_ns() - started) // 10 ** 9
    return result.wasSuccessful(), seconds


def main():
    """Запускает быстрые тесты (и глубокие, если указан --deep); код возврата 0 — всё прошло.

    Вход:  аргументы командной строки: --deep добавляет глубокие тесты.
    Выход: —
    """
    patterns = ['test_*.py'] + (['deep_*.py'] if '--deep' in sys.argv[1:] else [])
    ok = True
    for pattern in patterns:
        passed, seconds = run_pattern(pattern)
        print('Набор ' + pattern + ': ' + ('пройден' if passed else 'С ОШИБКАМИ') + ', секунд: ' + str(seconds))
        ok = ok and passed
        if pattern == 'test_*.py':
            if seconds > FAST_BUDGET_SECONDS:
                print('ОШИБКА: быстрые тесты дольше ' + str(FAST_BUDGET_SECONDS) + ' с. Их нужно ускорить.')
                ok = False
            elif seconds > WARN_SECONDS:
                print('Предупреждение: быстрые тесты стали медленными (' + str(seconds) + ' с).')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
