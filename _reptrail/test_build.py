"""Run with python3 _reptrail/test_build.py path/to/RepTrail/Subscription.json."""
import json
import sys
import unittest
from copy import deepcopy
from pathlib import Path

from build import generate, support_keys

source = json.loads(Path(sys.argv.pop(1)).read_text())


class PolicyBuild(unittest.TestCase):
    def test_published_files(self):
        pages = generate(source)
        self.assertEqual(len(pages), 24)
        for path, text in pages.items():
            self.assertEqual(path.read_text(), text, path)

    def test_reordered_sections(self):
        changed = deepcopy(source)
        original = generate(source)
        for item in changed.values():
            for kind in ('privacy', 'terms'):
                item[kind]['sections'].reverse()
        for path, text in generate(changed).items():
            if path.parent.name == 'support':
                self.assertEqual(original[path], text)

    def test_missing_warning_and_duplicate_section(self):
        for lang, keys in support_keys.items():
            for duplicate in (False, True):
                changed = deepcopy(source)
                sections = changed[lang]['privacy']['sections']
                row = next(row for row in sections if keys['warning'] in row)
                if duplicate:
                    sections.append(row)
                else:
                    row.remove(keys['warning'])
                with self.assertRaises(ValueError, msg=lang):
                    generate(changed)


if __name__ == '__main__':
    unittest.main()
