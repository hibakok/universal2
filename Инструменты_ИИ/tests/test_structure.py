"""Правила устройства репозитория: описания методов, уникальные имена, импорты, точность чисел, размеры, актуальность документации."""

import unittest
from pathlib import Path

import bootstrap   # должен идти раньше импорта core: настраивает sys.path
import build_docs
import checks
import codeinfo

ROOT = Path(__file__).resolve().parents[2]
MAP = ROOT / 'Документация' / '02_Карта_репозитория.md'
GENERATED_DIRS = ('Документация/Модули',)   # папки, где в карте достаточно упомянуть саму папку


class RulesTest(unittest.TestCase):
    def test_repository_follows_its_rules(self):
        self.assertEqual(checks.find_problems(ROOT), [])

    def test_method_cards_are_up_to_date(self):
        self.assertEqual(build_docs.stale_pages(ROOT), [])

    def test_every_core_function_has_a_card(self):
        pages = build_docs.render_all(ROOT)
        modules = codeinfo.scan_core(ROOT)
        for module in modules:
            page = pages[codeinfo.GENERATED_DOCS / (module['module'] + '.md')]
            for function in module['functions']:
                self.assertIn('### `' + function['name'] + '`', page)

    def test_core_does_not_import_tools(self):
        # Программа (core, main.py) не зависит от инструментов и тестов — их можно удалить без вреда для неё.
        modules = codeinfo.scan_core(ROOT)
        for module in modules:
            self.assertFalse({name for name in module['imports'] if 'Инструменты' in name}, module['file'])


class MapTest(unittest.TestCase):
    def test_map_mentions_every_file(self):
        text = MAP.read_text(encoding='utf-8')
        missing = []
        for path in codeinfo.repo_files(ROOT):
            name = path.as_posix()
            covered = name in text or any(name.startswith(folder + '/') and folder + '/' in text
                                          for folder in GENERATED_DIRS)
            if not covered:
                missing.append(name)
        self.assertEqual(missing, [], 'эти файлы не описаны в карте репозитория')

    def test_map_does_not_mention_missing_files(self):
        text = MAP.read_text(encoding='utf-8')
        existing = {path.as_posix() for path in codeinfo.repo_files(ROOT)}
        mentioned = {line.split('`')[1] for line in text.splitlines()
                     if line.startswith('- `') and '`' in line[3:]}
        stale = sorted(name for name in mentioned if name not in existing
                       and not any(name.startswith(folder + '/') for folder in GENERATED_DIRS))
        self.assertEqual(stale, [], 'в карте упомянуты несуществующие файлы')


if __name__ == '__main__':
    unittest.main()
