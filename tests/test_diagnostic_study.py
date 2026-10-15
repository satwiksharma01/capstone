import hashlib
import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch


class DiagnosticStudyTests(unittest.TestCase):
    def test_coefficient_correspondence_uses_field_specific_half_quantum(self):
        from tools.run_diagnostic_study import coefficient_correspondence
        polar = {'CL': .7168, 'CD': .00700, 'CDp': .00234, 'CM': -.0566,
                 'Top_Xtr': .3858, 'Bot_Xtr': .9999}
        high = {'CL': .71684, 'CD': .0070049, 'CDp': .0023449, 'CM': -.05656,
                'top_xtr': .38584, 'bot_xtr': .99994}
        self.assertEqual(coefficient_correspondence(high, polar)['state'], 'corresponds')
        for key, value in (('CL', .71686), ('CD', .0070051), ('CDp', .0023451),
                           ('CM', -.05654), ('top_xtr', .38586), ('bot_xtr', .99996)):
            with self.subTest(key=key):
                bad = high | {key: value}
                self.assertEqual(coefficient_correspondence(bad, polar)['state'], 'mismatch')

    def test_invalid_post_export_keeps_cold_geometry_and_failure_nulls(self):
        from test_diagnostic_exports import fixture, record
        from tools.run_diagnostic_study import annotate_attempt, diagnostic_plan
        case = next(c for c in diagnostic_plan() if c['designation'] == '2412' and c['build'] == 'diagnostic_dp').copy()
        case.update(panels=3, wake_token='3')
        pre = fixture(ready=False, converged=False).replace('COUNTS 3 3 3', 'COUNTS 3 0 3')
        pre = pre.replace('FLAGS F T T F F F F F', 'FLAGS F T F F F F F F')
        pre = '\n'.join(line for line in pre.splitlines() if not line.startswith('WAKE ')) + '\n'
        after = fixture().replace(record('SOLVED', 4, 1e6, 0, 1, .4), 'SOLVED NaN NaN NaN NaN NaN')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'before.txt').write_text(pre)
            (root / 'after.txt').write_text(after)
            (root / 'solver.log').write_text(' 17 rms: NaN max: Infinity C at 40 1\n')
            row = annotate_attempt({'run_state': 'timeout', 'accepted': False, 'CL': None, 'CD': None}, case, root)
        self.assertEqual(row['diagnostic_state'], 'invalid')
        self.assertEqual(row['before']['geometry']['chord'], 5)
        self.assertIsNone(row['after'])
        self.assertIsNone(row['diagnostic_measurements'])
        self.assertIsNone(row['high_precision_coefficients'])
        self.assertIsNone(row['last_logged_rms'])
        self.assertEqual(row['last_logged_rms_token'], 'NaN')
        self.assertIn('after', row['diagnostic_errors'])
        self.assertEqual(row['missing_diagnostic_exports'], ['cleared'])
        self.assertIsNone(row['CL'])
        self.assertIsNone(row['CD'])

    def test_valid_current_exports_measure_flow_and_require_cleared_readiness(self):
        from test_diagnostic_exports import fixture
        from tools.run_diagnostic_study import annotate_attempt, diagnostic_plan
        case = next(c for c in diagnostic_plan() if c['designation'] == '2412' and c['build'] == 'diagnostic_dp').copy()
        case.update(panels=3, wake_token='3')
        pre = fixture(ready=False, converged=False).replace('COUNTS 3 3 3', 'COUNTS 3 0 3')
        pre = pre.replace('FLAGS F T T F F F F F', 'FLAGS F T F F F F F F')
        pre = '\n'.join(line for line in pre.splitlines() if not line.startswith('WAKE ')) + '\n'
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'before.txt').write_text(pre)
            (root / 'after.txt').write_text(fixture())
            (root / 'cleared.txt').write_text(fixture(ready=False, converged=False))
            (root / 'solver.log').write_text(' 17 rms: 0.1000E-05 max: 0.001 C at 40 1\n')
            (root / 'polar.txt').write_text('alpha CL CD CDp CM Top_Xtr Bot_Xtr\n'
                                          '----- ------ ------- ------- ------ ------ ------\n'
                                          '4.000 .7000 .01000 .00200 -.0500 .0500 .5000\n')
            base = {'run_state': 'success', 'accepted': True, 'CL': .7, 'CD': .01}
            row = annotate_attempt(base.copy(), case, root)
            self.assertEqual(row['diagnostic_state'], 'valid')
            self.assertEqual(row['coefficient_correspondence']['state'], 'corresponds')
            self.assertEqual(row['high_precision_coefficients']['CL'], .7)
            self.assertTrue(row['diagnostic_measurements']['cp_identity_check'])
            self.assertEqual(row['flow_quality'], 'complete')
            self.assertFalse(row['iteration_budget_completed'])
            bad_check = row['diagnostic_measurements'] | {'cp_identity_check': False}
            with patch('tools.run_diagnostic_study.measure_diagnostics', return_value=bad_check):
                bad_cp = annotate_attempt(base.copy(), case, root)
            self.assertEqual(bad_cp['diagnostic_state'], 'invalid')
            self.assertIn('cp_identity', bad_cp['diagnostic_errors'])
            unaccepted = annotate_attempt(base | {'accepted': False, 'CL': None, 'CD': None}, case, root)
            self.assertEqual(unaccepted['diagnostic_state'], 'invalid')
            self.assertIn('acceptance_provenance', unaccepted['diagnostic_errors'])
            self.assertIsNotNone(unaccepted['after']['coefficients'])
            self.assertIsNone(unaccepted['high_precision_coefficients'])
            (root / 'cleared.txt').write_text(fixture())
            invalid = annotate_attempt(base.copy(), case, root)
            self.assertEqual(invalid['diagnostic_state'], 'invalid')
            self.assertIn('cleared', invalid['diagnostic_errors'])

    def test_iteration_deltas_require_both_saved_and_use_decimal_output_differences(self):
        from tools.run_diagnostic_study import diagnostic_plan, summarize
        pair = diagnostic_plan()[6:8]
        rows = [c | {'accepted': True, 'run_state': 'success', 'requested_iterations': c['iterations'],
                     'right_censored': False, 'last_logged_iteration': 150, 'last_logged_rms': 1e-6,
                     'iteration_budget_completed': False, 'diagnostic_measurements': None, 'before': None,
                     'after': None, 'diagnostic_state': 'missing', 'flow_quality': 'unavailable',
                     'coefficient_correspondence': None, 'CL': cl, 'CD': cd}
                for c, cl, cd in zip(pair, (1.0001, 1.0002), (.01995, .01991))]
        result = summarize(rows)['iteration_comparisons'][0]
        self.assertEqual(result['CL_delta'], .0001)
        self.assertEqual(result['CD_delta'], -.00004)
        rows[1].update(accepted=False, run_state='timeout', right_censored=True, CL=None, CD=None)
        result = summarize(rows)['iteration_comparisons'][0]
        self.assertEqual(result['state'], 'unresolved')
        self.assertIsNone(result['CL_delta'])
        self.assertIsNone(result['CD_delta'])

    def test_cli_prints_compact_summary_and_retains_full_result_on_disk(self):
        from tools.run_diagnostic_study import main
        summary = {'attempted': 12, 'saved_targets': 5, 'run_states': {'timeout': 7},
                   'matched_controls': [], 'iteration_comparisons': [], 'diagnostics': ['heavy parsed evidence']}
        with patch('sys.argv', ['run_diagnostic_study', '--output', 'unused']), \
                patch('tools.run_diagnostic_study.run_study', return_value=summary), \
                redirect_stdout(io.StringIO()) as output:
            main()
        printed = json.loads(output.getvalue())
        self.assertNotIn('diagnostics', printed)
        self.assertEqual(printed['attempted'], 12)

    def test_matched_controls_require_saved_seven_fields_and_pressure_surface_bytes(self):
        from tools.run_diagnostic_study import diagnostic_plan, summarize
        pair = diagnostic_plan()[:2]
        polar = {'alpha': 10, 'CL': 1.1, 'CD': .02, 'CDp': .01, 'CM': -.01, 'Top_Xtr': .02, 'Bot_Xtr': .5}
        rows = [c | {'accepted': True, 'run_state': 'success', 'polar_fields': polar.copy(),
                     'artifact_sha256': {'pressure.txt': 'pressure', 'surface.txt': 'surface',
                                         'boundary_layer.txt': c['build']},
                     'requested_iterations': 200, 'diagnostic_measurements': None, 'before': None,
                     'after': None, 'diagnostic_state': 'missing', 'flow_quality': 'unavailable',
                     'coefficient_correspondence': None} for c in pair]
        self.assertEqual(summarize(rows)['matched_controls'][0]['state'], 'exact_match')
        rows[1]['polar_fields']['Bot_Xtr'] = .5001
        self.assertEqual(summarize(rows)['matched_controls'][0]['state'], 'different')
        rows[1]['polar_fields']['Bot_Xtr'] = .5
        rows[1]['artifact_sha256'].pop('pressure.txt')
        self.assertEqual(summarize(rows)['matched_controls'][0]['state'], 'unresolved')
        rows[1]['accepted'] = False
        self.assertEqual(summarize(rows)['matched_controls'][0]['state'], 'unresolved')

    def builds(self, root):
        paths = {}
        for name in ('baseline', 'diagnostic'):
            path = root / name / 'xfoil.exe'
            path.parent.mkdir()
            path.write_bytes(name.encode())
            manifest = {'state': 'success', 'executable_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                        'precision': 'double', 'bounds_check': True, 'resolution_controls': True}
            if name == 'diagnostic':
                manifest.update(diagnostics=True, diagnostic_schema_version=1)
            path.with_name('manifest.json').write_text(json.dumps(manifest))
            paths[name] = path
        return paths

    def test_plan_freezes_twelve_unique_cold_attempts_and_diagnostic_adjacency(self):
        from tools.run_diagnostic_study import diagnostic_plan
        cases = diagnostic_plan()
        self.assertEqual(len(cases), 12)
        self.assertEqual(len({c['target_id'] for c in cases}), 12)
        matched = [c for c in cases if c['purpose'] == 'matched_control']
        self.assertEqual(len(matched), 6)
        self.assertEqual({(c['designation'], c['panels'], c['wake_token']) for c in matched},
                         {('0008', 1600, '128'), ('2412', 1600, '512'), ('6208', 400, '128')})
        followups = [c for c in cases if c['purpose'] == 'failed_case_followup']
        self.assertEqual(len(followups), 6)
        self.assertEqual({(c['designation'], c['panels'], c['wake_token'], c['iterations']) for c in followups},
                         {(code, n, w, it) for code, n, w in
                          [('0008', 1600, '256'), ('6208', 800, '256'), ('6208', 1600, '128')]
                          for it in (200, 400)})
        for case in cases:
            script = case['input_script']
            self.assertEqual(script.count('\nALFA '), 1)
            self.assertEqual(case['timeout_s'], 120)
            self.assertIn(f"\nITER {case['iterations']}\n", script)
            self.assertIn('\nPSAV surface.txt\nOPER\n', script)
            if case['build'] == 'diagnostic_dp':
                self.assertIn(f"\nWN {case['wake_token']}\nDXPR before.txt\nPACC\n", script)
                self.assertIn(f"\nALFA {case['alpha_deg']}\nDXPR after.txt\nDUMP ", script)
                self.assertIn('\nCPWR pressure.txt\nDXPR cleared.txt\nPACC\n', script)
            else:
                self.assertNotIn('DXPR', script)

    def test_attempt_rejects_inconsistent_or_unbounded_budgets_before_mkdir(self):
        from tools.run_solver_build_verification import run_attempt, verification_plan
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            case = verification_plan()[0]
            for iterations, timeout in ((201, 60), (0, 60), (1001, 60), (200, 0), (200, 121)):
                with self.subTest(iterations=iterations, timeout=timeout):
                    with self.assertRaisesRegex(ValueError, 'ITER|iterations|timeout'):
                        run_attempt(case, root / 'unused.exe', root / 'attempt',
                                    iterations=iterations, timeout_s=timeout)
                    self.assertFalse((root / 'attempt').exists())

    def test_real_attempt_records_and_uses_requested_budgets(self):
        from tools.run_solver_build_verification import run_attempt, verification_plan
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            exe = root / 'xfoil.exe'
            exe.write_bytes(b'fixture')
            case = verification_plan()[0].copy()
            case['input_script'] = case['input_script'].replace('ITER 200', 'ITER 400')

            def timeout(command, **kwargs):
                self.assertEqual(kwargs['timeout'], 120)
                settings = json.loads((kwargs['cwd'] / 'settings.json').read_text())
                self.assertEqual(settings['iterations'], 400)
                self.assertEqual(settings['timeout_s'], 120)
                kwargs['stdout'].write(' 17 rms: 0.1200E-02 max: 0.2500E-01 C at 40 1\n')
                raise subprocess.TimeoutExpired(command, kwargs['timeout'])

            with patch('tools.run_solver_build_verification.subprocess.run', timeout):
                row = run_attempt(case, exe, root / 'attempt', iterations=400, timeout_s=120)
            self.assertEqual(row['run_state'], 'timeout')
            self.assertEqual(row['failure_reason'], 'Solver exceeded 120 seconds.')
            self.assertIsNone(row['CL'])
            self.assertIsNone(row['CD'])

    def test_unverified_build_or_manifest_is_rejected_before_evidence(self):
        from tools.run_diagnostic_study import run_study
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paths = self.builds(root)
            with self.assertRaisesRegex(ValueError, 'hash'):
                run_study(paths['baseline'], paths['diagnostic'], root / 'study')
            self.assertFalse((root / 'study').exists())
            with patch('tools.run_diagnostic_study.EXPECTED_BASELINE_SHA256',
                       hashlib.sha256(paths['baseline'].read_bytes()).hexdigest()), \
                    patch('tools.run_diagnostic_study.EXPECTED_DIAGNOSTIC_SHA256',
                          hashlib.sha256(paths['diagnostic'].read_bytes()).hexdigest()):
                paths['diagnostic'].with_name('manifest.json').write_text('{}')
                with self.assertRaisesRegex(ValueError, 'manifest'):
                    run_study(paths['baseline'], paths['diagnostic'], root / 'study')
            self.assertFalse((root / 'study').exists())

    def test_freeze_precedes_calls_and_timeout_keeps_null_coefficients(self):
        from tools.run_diagnostic_study import diagnostic_plan, run_study
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paths = self.builds(root)
            output = root / 'study'
            cases = [c for c in diagnostic_plan() if c['purpose'] == 'failed_case_followup'][:1]

            def timeout(command, **kwargs):
                self.assertTrue((output / 'study_plan.json').is_file())
                manifest = json.loads((output / 'manifest.json').read_text())
                self.assertIn('tools/diagnostic_exports.py', manifest['source_sha256'])
                self.assertTrue((output / 'source_snapshot/tools/build_xfoil.py').is_file())
                self.assertEqual(kwargs['timeout'], 120)
                kwargs['stdout'].write(' 17 rms: 0.1200E-02 max: 0.2500E-01 C at 40 1\n')
                raise subprocess.TimeoutExpired(command, 120)

            with patch('tools.run_diagnostic_study.EXPECTED_BASELINE_SHA256',
                       hashlib.sha256(paths['baseline'].read_bytes()).hexdigest()), \
                    patch('tools.run_diagnostic_study.EXPECTED_DIAGNOSTIC_SHA256',
                          hashlib.sha256(paths['diagnostic'].read_bytes()).hexdigest()), \
                    patch('tools.run_diagnostic_study.diagnostic_plan', return_value=cases), \
                    patch('tools.run_solver_build_verification.subprocess.run', timeout), \
                    redirect_stdout(io.StringIO()):
                summary = run_study(paths['baseline'], paths['diagnostic'], output)
            row = json.loads((output / 'attempts.jsonl').read_text())
            self.assertEqual(row['run_state'], 'timeout')
            self.assertIsNone(row['CL'])
            self.assertIsNone(row['CD'])
            self.assertIsNone(row['after'])
            self.assertIsNone(row['diagnostic_measurements'])
            self.assertEqual(row['last_logged_iteration'], 17)
            self.assertEqual(row['last_logged_rms'], .0012)
            self.assertEqual(summary['iteration_comparisons'][0]['state'], 'unresolved')
            self.assertEqual(summary['training_gate'], 'blocked')
            self.assertFalse((output / 'labels.csv').exists())


if __name__ == '__main__':
    unittest.main()
