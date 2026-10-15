"""Trust boundaries and one-factor controls for the resolution experiment."""

import hashlib
import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tools.run_resolution_study import full_polar_point, resolution_plan, run_study, summarize_series


class ResolutionStudyTests(unittest.TestCase):
    def test_empty_series_cannot_be_complete(self):
        self.assertFalse(summarize_series([], 'panels')['complete'])

    def test_saved_rows_with_distribution_warnings_stay_explicitly_unresolved(self):
        rows = [{'panels': n, 'accepted': True, 'measurement_state': 'valid',
                 'distribution_warning': warning, 'CL': 1.0, 'CD': .02}
                for n, warning in ((800, False), (1600, True))]
        summary = summarize_series(rows, 'panels')
        self.assertTrue(summary['complete'])
        self.assertEqual(summary['complete_interpretation'], 'Saved targets and exports only; not mesh quality or accuracy.')
        self.assertTrue(summary['levels'][1]['distribution_warning'])
        self.assertTrue(summary['adjacent_changes'][0]['distribution_warning'])
        self.assertEqual(summary['mesh_quality'], 'unresolved')

    def test_full_target_retains_transition_fields_and_rejects_duplicates(self):
        text = ('alpha CL CD CDp CM Top_Xtr Bot_Xtr\n'
                '----- ------ ------ ------ ------ ------ ------\n'
                '4.000 .7168 .00701 .00234 -.0566 .3858 .9999\n')
        point = full_polar_point(text, 4)
        self.assertEqual(point['Top_Xtr'], .3858)
        self.assertEqual(point['Bot_Xtr'], .9999)
        self.assertEqual(point['CD'], .00701)
        with self.assertRaisesRegex(ValueError, 'Multiple'):
            full_polar_point(text + '4.000 .7168 .00701 .00234 -.0566 .3858 .9999\n', 4)

    def test_unique_fixed_plan_separates_settings_and_preserves_cross_checks(self):
        cases = resolution_plan()
        self.assertEqual(len(cases), 36)
        self.assertEqual(len({r['target_id'] for r in cases}), 36)
        self.assertEqual(len({(r['designation'], r['reynolds'], r['alpha_deg'],
                               r['panels'], r['wake_token']) for r in cases}), 36)
        for code in ('0008', '2412', '6208'):
            group = [r for r in cases if r['designation'] == code]
            for wake in ('128', '256'):
                surface = sorted((r for r in group if r['wake_token'] == wake),
                                 key=lambda r: r['panels'])
                self.assertEqual([r['panels'] for r in surface], [200, 400, 800, 1600])
                stripped = [r['input_script'].replace(f"N {r['panels']}\n", 'N COUNT\n')
                            for r in surface]
                self.assertEqual(len(set(stripped)), 1)
            wake = [r for r in group if r['panels'] == 1600]
            self.assertEqual({r['wake_token'] for r in wake}, {'16', '32', '64', '128', '256', '512'})
            for row in group:
                self.assertIn('\nPSAV surface.txt\nOPER\n', row['input_script'])
                self.assertIn('\nWN ' + row['wake_token'] + '\n', row['input_script'])
                self.assertNotIn('WAK ', row['input_script'])
                self.assertEqual(row['build'], 'controlled_dp')

    def test_differences_use_adjacent_levels_and_never_bridge_failed_results(self):
        rows = [{'panels': n, 'wake_token': '128', 'accepted': ok,
                 'measurement_state': 'valid', 'CL': cl, 'CD': cd}
                for n, ok, cl, cd in [(200, True, 1.0, .02), (400, False, None, None),
                                      (800, True, 1.0004, .01995), (1600, True, 1.0005, .01991)]]
        result = summarize_series(rows, 'panels')
        self.assertFalse(result['complete'])
        self.assertIsNone(result['adjacent_changes'][0]['CD_delta'])
        self.assertIsNone(result['adjacent_changes'][1]['CD_delta'])
        self.assertEqual(result['adjacent_changes'][2]['CD_delta'], -.00004)
        self.assertEqual(result['adjacent_changes'][2]['CL_delta'], .0001)
        self.assertEqual(result['output_difference_rounding_radius'], {'CL': .0001, 'CD': .00001})
        self.assertIsNone(result['numerical_error_bound'])

    def test_plan_snapshot_precedes_attempt_and_timeout_stays_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            executable = root / 'xfoil.exe'
            executable.write_bytes(b'fake controlled solver')
            output = root / 'study'
            only = resolution_plan()[:1]

            def timeout(command, **kwargs):
                self.assertTrue((output / 'study_plan.json').is_file())
                self.assertTrue((output / 'manifest.json').is_file())
                self.assertTrue((output / 'source_snapshot/tools/run_resolution_study.py').is_file())
                self.assertTrue((kwargs['cwd'] / 'input.in').is_file())
                raise subprocess.TimeoutExpired(command, 60)

            with patch('tools.run_resolution_study.EXPECTED_SOLVER_SHA256',
                       hashlib.sha256(executable.read_bytes()).hexdigest()), \
                 patch('tools.run_resolution_study.resolution_plan', return_value=only), \
                 patch('tools.run_solver_build_verification.subprocess.run', side_effect=timeout), \
                 redirect_stdout(io.StringIO()):
                summary = run_study(executable, output)
            self.assertEqual(summary['attempted'], 1)
            self.assertEqual(summary['saved_targets'], 0)
            self.assertEqual(summary['training_gate'], 'blocked')
            row = json.loads((output / 'attempts.jsonl').read_text())
            self.assertEqual(row['run_state'], 'timeout')
            self.assertIsNone(row['CD'])
            self.assertIsNone(row['measurements'])
            self.assertFalse((output / 'labels.csv').exists())
            with self.assertRaises(FileExistsError):
                run_study(executable, output)

    def test_unverified_executable_is_rejected_before_creating_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            executable = root / 'xfoil.exe'
            executable.write_bytes(b'wrong build')
            with self.assertRaisesRegex(ValueError, 'hash'):
                run_study(executable, root / 'study')
            self.assertFalse((root / 'study').exists())


if __name__ == '__main__':
    unittest.main()
