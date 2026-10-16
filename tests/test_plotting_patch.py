import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.patch_plotting import patch_sources, patched_source


ROUTINE = ("      subroutine GETWINSIZE(XSIZE,YSIZE)\n"
           "C...Returns current size of graphics window in absolute (page) units\n"
           "      include 'pltlib.inc'\nC\n"
           "      XSIZE = float(GX_SIZ) / G_SCALE\n"
           "      YSIZE = float(GY_SIZ) / G_SCALE\n"
           "      return\n      end\n")


class PlottingPatchTests(unittest.TestCase):
    def test_unknown_source_and_repeat_application_leave_files_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / 'plotlib/plt_base.f'
            path.parent.mkdir()
            path.write_bytes(b'unknown source')
            with self.assertRaisesRegex(ValueError, 'SHA256'):
                patch_sources(root)
            self.assertEqual(path.read_bytes(), b'unknown source')
            original = ROUTINE.encode('ascii')
            path.write_bytes(original)
            with patch('tools.patch_plotting.ORIGINAL_SHA256', hashlib.sha256(original).hexdigest()):
                record = patch_sources(root)
                saved = path.read_bytes()
                self.assertEqual(record['files']['plotlib/plt_base.f']['before_sha256'],
                                 hashlib.sha256(original).hexdigest())
                self.assertEqual(record['files']['plotlib/plt_base.f']['after_sha256'],
                                 hashlib.sha256(saved).hexdigest())
                with self.assertRaisesRegex(ValueError, 'SHA256'):
                    patch_sources(root)
                self.assertEqual(path.read_bytes(), saved)

    def test_matching_hash_without_exact_routine_is_rejected(self):
        for text in ('unrelated', ROUTINE + ROUTINE):
            content = text.encode('ascii')
            with self.subTest(text=text[:20]), \
                    patch('tools.patch_plotting.ORIGINAL_SHA256', hashlib.sha256(content).hexdigest()):
                with self.assertRaisesRegex(ValueError, 'exactly one'):
                    patched_source(content)

    def test_patch_keeps_surrounding_source_and_fixed_form_columns(self):
        content = ('C before\n' + ROUTINE + 'C after\n').encode('ascii')
        with patch('tools.patch_plotting.ORIGINAL_SHA256', hashlib.sha256(content).hexdigest()):
            result = patched_source(content).decode('ascii')
        self.assertTrue(result.startswith('C before\n'))
        self.assertTrue(result.endswith('C after\n'))
        for line in result.splitlines():
            if not line.startswith('C'):
                self.assertLessEqual(len(line), 72)


if __name__ == '__main__':
    unittest.main()
