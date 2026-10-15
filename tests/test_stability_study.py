import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from test_diagnostic_exports import fixture, record


def pre_export():
    text = fixture(ready=False, converged=False).replace('COUNTS 3 3 3', 'COUNTS 3 0 3')
    text = text.replace('FLAGS F T T F F F F F', 'FLAGS F T F F F F F F')
    return '\n'.join(line for line in text.splitlines() if not line.startswith('WAKE '))+'\n'


def polar(angles):
    return ('Calculated polar for: NACA 2412\n'
            '1 1 Reynolds number fixed Mach number fixed\n'
            'xtrf = 1.000 (top) 1.000 (bottom)\n'
            'Mach = .000 Re = 1.000 e 6 Ncrit = 9.000\n'
            'alpha CL CD CDp CM Top_Xtr Bot_Xtr\n'
            '----- ------ ------- ------- ------ ------ ------\n' +
            ''.join(f'{angle:.3f} .7000 .01000 .00200 -.0500 .0500 .5000\n' for angle in angles))


class FakeProcess:
    def __init__(self, command, *, cwd, stdout, **kwargs):
        self.root, self.log = Path(cwd), stdout
        self.stdin, self.returncode, self.angles = self, None, []
        self.command = command
        self.current = None
        self.environment = kwargs['env']
        self.seed_failure = False

    def write(self, text):
        for line in text.splitlines():
            if line.startswith('VACC '):
                self.vacc = float(line.split()[1])
            elif line.startswith('WDEF '):
                (self.root / 'effective.def').write_text(f' 1 0.0000 {self.vacc:.4f} | MAtype Mach Vaccel\n')
            elif line.startswith('ALFA '):
                self.current = float(line.split()[1])
                self.log.write(f' 17 rms: 0.1000E-05 max: .001 C at 40 1\n'.encode())
                self.log.flush()
                if not self.seed_failure:
                    self.angles.append(self.current)
                (self.root / 'polar.txt').write_text(polar(self.angles))
            elif line.startswith('DXPR '):
                name = line.split()[1]
                if name == 'before.txt':
                    text = pre_export()
                elif name == 'cleared.txt':
                    text = fixture(ready=False, converged=False)
                else:
                    text = fixture(converged=not self.seed_failure).replace(
                        record('SOLVED', 4, 1e6, 0, 1, .4), record('SOLVED', self.current, 1e6, 0, 1, .4))
                (self.root / name).write_text(text)
            elif line == 'QUIT':
                self.returncode = 0

    def flush(self):
        pass

    def close(self):
        pass

    def poll(self):
        return self.returncode

    def wait(self, timeout=None):
        if self.returncode is None:
            raise subprocess.TimeoutExpired(self.command, timeout)
        return self.returncode

    def kill(self):
        self.returncode = -9


class StabilityStudyTests(unittest.TestCase):
    def small_case(self, continuation=False):
        from tools.run_stability_study import stability_plan
        case = next(c for c in stability_plan() if c['designation'] == '2412'
                    and c['initialization'] == ('angle_continuation' if continuation else 'cold')
                    and c['vacc'] == .01).copy()
        case.update(panels=3, wake_token='3')
        return case

    def test_frozen_factorial_has_exact_paths_and_per_alfa_watchdogs(self):
        from tools.run_stability_study import stability_plan
        plan = stability_plan()
        self.assertEqual(len(plan), 16)
        self.assertEqual(len({c['target_id'] for c in plan}), 16)
        for case in plan:
            seeds = [s['alpha_deg'] for s in case['steps'] if s['role'] == 'seed']
            target = case['alpha_deg']
            expected = list(range(0, target, 1 if target > 0 else -1))
            self.assertEqual(seeds, expected if case['initialization'] == 'angle_continuation' else [])
            self.assertEqual(case['steps'][-1]['alpha_deg'], target)
            self.assertEqual(case['steps'][-1]['role'], 'target')
            self.assertEqual(case['iterations'], 200)
            self.assertEqual(case['stage_timeout_s'], 120)
            self.assertIn(f"VACC {case['vacc']:g}\n", case['setup_script'])
            self.assertIn('\nWDEF effective.def\nOPER\nDXPR before.txt\n', case['setup_script'])
            self.assertNotIn('ALFA', case['setup_script'])
            self.assertEqual(case['input_script'], case['setup_script'] +
                             ''.join(s['input_script'] for s in case['steps']) + case['finalization_script'])

    def test_effective_vacc_comes_from_labelled_settings_line(self):
        from tools.run_stability_study import effective_vacc
        self.assertEqual(effective_vacc(' 1 0.0000 .0100 | MAtype Mach Vaccel\n', .01), .01)
        for text in (' .01\n', '1 0.0 .0000 | MAtype Mach Vaccel\n',
                     '1 0.0 NaN | MAtype Mach Vaccel\n',
                     '1 0.0 .0100 | MAtype Mach Vaccel\n1 0.0 .0100 | MAtype Mach Vaccel\n'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                effective_vacc(text, .01)

    def test_successful_steps_keep_current_exports_and_sent_input(self):
        from tools.run_stability_study import run_cell
        case = self.small_case(continuation=True)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)/'cell'
            with patch('tools.run_stability_study.subprocess.Popen', FakeProcess):
                result = run_cell(case, Path('unused.exe'), root)
            self.assertTrue(result['accepted'])
            self.assertEqual(result['target_state'], 'saved_target')
            self.assertEqual(len(result['steps']), 5)
            self.assertEqual(result['high_precision_coefficients']['CL'], .7)
            self.assertEqual(result['CL'], .7)
            self.assertEqual((root/'sent.in').read_text(), case['input_script'])
            self.assertEqual(result['steps'][-1]['last_logged_iteration'], 17)
            self.assertEqual(result['steps'][-1]['residual_history'][0]['rms'], 1e-6)
            self.assertEqual(result['steps'][0]['role'], 'seed')
            self.assertEqual(result['effective_vacc'], .01)
            self.assertTrue((root/'cleared.txt').exists())

    def test_nonconverged_seed_stops_before_target_and_never_labels_it(self):
        from tools.run_stability_study import run_cell
        case = self.small_case(continuation=True)
        def failed(*args, **kwargs):
            process = FakeProcess(*args, **kwargs)
            process.seed_failure = True
            return process
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)/'cell'
            with patch('tools.run_stability_study.subprocess.Popen', failed):
                result = run_cell(case, Path('unused.exe'), root)
            sent = (root/'sent.in').read_text()
            self.assertEqual(len(result['steps']), 1)
            self.assertEqual(result['steps'][0]['state'], 'nonconverged')
            self.assertEqual(result['target_state'], 'not_attempted')
            self.assertNotIn('ALFA 4\n', sent)
            self.assertNotIn('DUMP ', sent)
            self.assertFalse(result['accepted'])
            self.assertIsNone(result['CL'])
            self.assertIsNone(result['CD'])
            self.assertIsNone(result['high_precision_coefficients'])

    def test_timeout_is_stage_censoring_and_seed_target_is_not_attempted(self):
        from tools.run_stability_study import run_cell, wait_export
        case = self.small_case(continuation=True)
        def timeout(process, path, timeout_s):
            if path.name.startswith('step_'):
                raise subprocess.TimeoutExpired(process.command, timeout_s)
            return wait_export(process, path, timeout_s)
        with tempfile.TemporaryDirectory() as temp:
            with patch('tools.run_stability_study.subprocess.Popen', FakeProcess), \
                    patch('tools.run_stability_study.wait_export', timeout):
                result = run_cell(case, Path('unused.exe'), Path(temp)/'cell')
        self.assertEqual(result['steps'][0]['state'], 'timeout')
        self.assertTrue(result['steps'][0]['right_censored'])
        self.assertFalse(result['steps'][0]['iteration_budget_completed'])
        self.assertEqual(result['target_state'], 'not_attempted')
        self.assertIsNone(result['CL'])

    def test_duplicate_polar_and_changed_geometry_are_invalid(self):
        from tools.run_stability_study import validate_step
        from tools.diagnostic_exports import parse_diagnostics
        case = self.small_case()
        before = parse_diagnostics(pre_export())
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root/'step_001.txt').write_text(fixture())
            (root/'polar.txt').write_text(polar([4, 4]))
            with self.assertRaisesRegex(ValueError, 'Multiple'):
                validate_step(root, case, case['steps'][-1], before)
            (root/'polar.txt').write_text(polar([4]))
            before['geometry']['wake_length'] = 2
            with self.assertRaisesRegex(ValueError, 'geometry'):
                validate_step(root, case, case['steps'][-1], before)

    def test_later_timeout_before_first_residual_does_not_reuse_seed_history(self):
        from tools.run_stability_study import run_cell, wait_export
        case = self.small_case(continuation=True)
        class SilentSecond(FakeProcess):
            def write(self, text):
                if text.startswith('ALFA 1\n'):
                    return
                super().write(text)
        def timeout(process, path, timeout_s):
            if path.name == 'step_002.txt':
                raise subprocess.TimeoutExpired(process.command, timeout_s)
            return wait_export(process, path, timeout_s)
        with tempfile.TemporaryDirectory() as temp:
            with patch('tools.run_stability_study.subprocess.Popen', SilentSecond), \
                    patch('tools.run_stability_study.wait_export', timeout):
                result = run_cell(case, Path('unused.exe'), Path(temp)/'cell')
        self.assertEqual(result['steps'][0]['last_logged_iteration'], 17)
        self.assertEqual(result['steps'][1]['residual_history'], [])
        self.assertIsNone(result['steps'][1]['last_logged_iteration'])
        self.assertIsNone(result['steps'][1]['last_logged_rms'])
        self.assertEqual(result['target_state'], 'not_attempted')

    def test_process_error_after_saved_target_rejects_target(self):
        from tools.run_stability_study import run_cell
        case = self.small_case()
        class BadExit(FakeProcess):
            def write(self, text):
                super().write(text)
                if 'QUIT\n' in text:
                    self.returncode = 1
        with tempfile.TemporaryDirectory() as temp:
            with patch('tools.run_stability_study.subprocess.Popen', BadExit):
                result = run_cell(case, Path('unused.exe'), Path(temp)/'cell')
        self.assertTrue(result['steps'][-1]['accepted'])
        self.assertEqual(result['target_state'], 'invalid')
        self.assertFalse(result['accepted'])
        self.assertIsNone(result['high_precision_coefficients'])
        self.assertIsNone(result['CL'])

    def test_unsupported_setup_stops_before_any_alfa(self):
        from tools.run_stability_study import run_cell
        class BadSetup(FakeProcess):
            def write(self, text):
                super().write(text)
                if 'DXPR before.txt\n' in text:
                    self.log.write(b'WN command not recognized\n')
                    self.log.flush()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)/'cell'
            with patch('tools.run_stability_study.subprocess.Popen', BadSetup):
                result = run_cell(self.small_case(True), Path('unused.exe'), root)
            self.assertNotIn('ALFA ', (root/'sent.in').read_text())
        self.assertEqual(result['steps'], [])
        self.assertEqual(result['setup_state'], 'invalid')
        self.assertEqual(result['target_state'], 'not_attempted')

    def test_printed_limit_followed_by_missing_export_is_not_completed_budget(self):
        from tools.run_stability_study import run_cell
        class CrashAtLimit(FakeProcess):
            def write(self, text):
                if text.startswith('ALFA '):
                    self.log.write(b'200 rms: .8000E+00 max: .001 C at 40 1\n')
                    self.log.flush()
                    self.returncode = 1
                else:
                    super().write(text)
        with tempfile.TemporaryDirectory() as temp:
            with patch('tools.run_stability_study.subprocess.Popen', CrashAtLimit):
                result = run_cell(self.small_case(), Path('unused.exe'), Path(temp)/'cell')
        self.assertEqual(result['steps'][0]['last_logged_iteration'], 200)
        self.assertEqual(result['steps'][0]['state'], 'invalid')
        self.assertFalse(result['steps'][0]['iteration_budget_completed'])

    def test_all_freezes_exist_before_first_process_and_existing_output_is_rejected(self):
        from tools.run_stability_study import run_study
        from tools.run_solver_build_verification import digest
        case = self.small_case()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)/'study'
            def frozen(*args, **kwargs):
                manifest = json.loads((root/'manifest.json').read_text())
                self.assertEqual(manifest['plan_sha256'], digest((root/'study_plan.json').read_bytes()))
                self.assertTrue((root/'build_manifest.json').is_file())
                self.assertEqual((root/'frozen_inputs'/(case['target_id']+'.in')).read_text(), case['input_script'])
                self.assertEqual(manifest['frozen_input_sha256'][case['target_id']],
                                 digest(case['input_script'].encode('ascii')))
                self.assertTrue((root/'frozen_inputs'/(case['target_id']+'.dat')).is_file())
                self.assertTrue((root/'source_snapshot/tools/run_stability_study.py').is_file())
                self.assertFalse((Path(kwargs['cwd'])/'xfoil.def').exists())
                return FakeProcess(*args, **kwargs)
            with patch('tools.run_stability_study._verified_build', return_value=(Path('unused.exe'), b'{}', {})), \
                    patch('tools.run_stability_study.stability_plan', return_value=[case]), \
                    patch('tools.run_stability_study.subprocess.Popen', frozen), \
                    patch('sys.stdout', new_callable=io.StringIO):
                summary = run_study(Path('unused.exe'), root)
                self.assertEqual(summary['saved_targets'], 1)
                with self.assertRaises(FileExistsError):
                    run_study(Path('unused.exe'), root)

    def test_summary_deltas_require_both_saved_targets(self):
        from tools.run_stability_study import summarize
        rows = [self.small_case() | {'target_state': 'saved_target', 'accepted': True, 'CL': .7, 'CD': .01,
                                    'high_precision_coefficients': {'CL': .70001, 'CD': .010001}, 'steps': []},
                self.small_case() | {'vacc': 0, 'target_state': 'timeout', 'accepted': False,
                                    'CL': None, 'CD': None, 'high_precision_coefficients': None, 'steps': []}]
        summary = summarize(rows)
        vacc = next(c for c in summary['comparisons'] if c['factor'] == 'vacc' and c['fixed'] == 'cold')
        self.assertEqual(vacc['state'], 'unresolved')
        self.assertIsNone(vacc['CL_delta'])
        self.assertIsNone(vacc['CD_delta'])
        self.assertEqual(summary['training_gate'], 'blocked')


if __name__ == '__main__':
    unittest.main()
