import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.run_stability_study import run_cell, stability_plan


class StabilityMetadataTests(unittest.TestCase):
    def test_recorded_density_matches_the_requested_command(self):
        for density in (1, 1.5, 2):
            with self.subTest(density=density), tempfile.TemporaryDirectory() as temporary:
                case = stability_plan()[5]
                if density != 1:
                    case['refined_area_density_ratio'] = density
                    for key in ('setup_script', 'input_script'):
                        case[key] = case[key].replace('\nR 1\n', f'\nR {density:g}\n')
                output = Path(temporary)/'case'
                with patch('tools.run_stability_study.subprocess.Popen', side_effect=OSError('No solver launched')):
                    run_cell(case, 'unused.exe', output)
                settings = json.loads((output/'settings.json').read_text(encoding='utf-8'))
                self.assertEqual(settings['refined_area_density_ratio'], density)


if __name__ == '__main__':
    unittest.main()
