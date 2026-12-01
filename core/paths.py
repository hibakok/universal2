"""Все пути программы отсчитываются от папки, где лежит main.py.

Поэтому программа работает одинаково при запуске из любого места и двойным кликом.
"""

from pathlib import Path

TASK_RELATIVE = Path('данные') / 'задача.txt'      # файл задачи по умолчанию
STATE_RELATIVE = Path('сохранения') / 'состояние.json'
OUTDATED_RELATIVE = Path('сохранения') / 'состояние_не_подходит.json'
BEST_DEFAULT = 'лучшая_особь.txt'                 # имя по умолчанию для пункта меню 3
POPULATION_DEFAULT = 'популяция.json'             # имя по умолчанию для пунктов меню 4 и 5


def program_root():
    """Папка, где лежит main.py (корень программы).

    Вход:  —
    Выход: Path.
    """
    return Path(__file__).resolve().parent.parent


def task_path(root, override=None):
    """Путь к файлу задачи: указанный в командной строке или файл по умолчанию.

    Вход:  root — корень программы (Path); override — путь из командной строки или None.
    Выход: Path.
    """
    if override:
        return resolve_path(root, override)
    return root / TASK_RELATIVE


def state_path(root):
    """Путь к файлу, в котором программа сама хранит прогресс эволюции.

    Вход:  root — корень программы (Path).
    Выход: Path.
    """
    return root / STATE_RELATIVE


def outdated_state_path(root):
    """Куда откладывается старый прогресс, если он не подходит новой задаче.

    Вход:  root — корень программы (Path).
    Выход: Path.
    """
    return root / OUTDATED_RELATIVE


def resolve_path(root, name):
    """Полный путь по имени: относительные имена отсчитываются от корня программы.

    Вход:  root — корень программы (Path); name — имя файла, введённое пользователем.
    Выход: Path.
    """
    path = Path(name.strip())
    return path if path.is_absolute() else root / path
