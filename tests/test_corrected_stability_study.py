import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import run_corrected_stability_study as corrected
from tools.run_solver_build_verification import digest
from tools.run_stability_study import stability_plan


def build_fixture(root):
    executable = root/'xfoil.exe'
    executable.write_bytes(b'corrected test solver; never executed')
    manifest = {'state': 'success', 'executable_sha256': digest(executable.read_bytes()),
                'precision': 'double', 'bounds_check': True, 'resolution_controls': True,
                'diagnostics': True, 'diagnostic_schema_version': 1, 'headless_plot_fix': True,
                'precision_probe': {'real_bits': 64, 'double_precision_bits': 64},
                'source_archive_sha256': 'a'*64, 'source_patched_sha256': {'src/xoper.f': 'b'*64},
                'patch_driver_sha256': 'c'*64, 'diagnostic_patch_driver_sha256': 'd'*64,
                'plotting_patch_driver_sha256': 'e'*64, 'build_driver_sha256': 'f'*64,
                'resolution_patch': {'files': {'xoper.f': {'after_sha256': 'b'*64}}},
                'diagnostic_patch': {'files': {'src/xoper.f': {'after_sha256': 'b'*64}}},
                'plotting_patch': {'files': {'plotlib/plt_base.f': {'after_sha256': '1'*64}}}}
    content = json.dumps(manifest).encode('ascii')
    executable.with_name('manifest.json').write_bytes(content)
    return executable, content, manifest


class CorrectedStabilityStudyTests(unittest.TestCase):
    def pins(self, executable, content):
        return patch.multiple(corrected, EXPECTED_CORRECTED_SHA256=digest(executable.read_bytes()),
                              EXPECTED_CORRECTED_MANIFEST_SHA256=digest(content))

    def test_wrong_executable_or_changed_manifest_creates_no_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            executable, content, _ = build_fixture(root)
            for changed in ('executable', 'manifest'):
                with self.subTest(changed=changed), self.pins(executable, content), \
                        patch.object(corrected, 'run_cell') as run:
                    path = executable if changed == 'executable' else executable.with_name('manifest.json')
                    original = path.read_bytes()
                    path.write_bytes(original+b' ')
                    with self.assertRaisesRegex(ValueError, 'hash|manifest'):
                        corrected.run_study(executable, root/'study')
                    self.assertFalse((root/'study').exists())
                    run.assert_not_called()
                    path.write_bytes(original)

    def test_build_contract_rejects_missing_fix_precision_bounds_or_schema(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            executable, _, manifest = build_fixture(root)
            changes = ({'headless_plot_fix': False}, {'precision_probe': {'real_bits': 32, 'double_precision_bits': 64}},
                       {'precision_probe': {}}, {'bounds_check': False}, {'diagnostic_schema_version': 2})
            for change in changes:
                content = json.dumps(manifest | change).encode('ascii')
                executable.with_name('manifest.json').write_bytes(content)
                with self.subTest(change=change), self.pins(executable, content), \
                        patch.object(corrected, 'run_cell') as run, self.assertRaises(ValueError):
                    corrected.run_study(executable, root/'study')
                self.assertFalse((root/'study').exists())
                run.assert_not_called()

    def test_full_protocol_and_provenance_are_frozen_before_first_cell(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            executable, content, build = build_fixture(root)
            output = root/'stability-study-002'
            original_plan = stability_plan()
            observed = []
            def cell(case, checked, directory):
                frozen = json.loads((output/'study_plan.json').read_text())
                self.assertEqual(frozen['cells'], json.loads(json.dumps(original_plan)))
                self.assertEqual(checked, executable.resolve())
                manifest = json.loads((output/'manifest.json').read_text())
                self.assertEqual(manifest['study_id'], 'stability-study-002')
                self.assertEqual(manifest['plan_sha256'], digest((output/'study_plan.json').read_bytes()))
                self.assertEqual(manifest['build']['build_manifest_sha256'], digest(content))
                self.assertEqual((output/'build_manifest.json').read_bytes(), content)
                self.assertEqual(manifest['corrected_build_provenance'],
                                 {key: build[key] for key in corrected.PROVENANCE_FIELDS})
                for relative, expected in manifest['source_sha256'].items():
                    self.assertEqual(digest((output/'source_snapshot'/relative).read_bytes()), expected)
                self.assertIn('tools/run_corrected_stability_study.py', manifest['source_sha256'])
                self.assertIn('tools/run_stability_study.py', manifest['source_sha256'])
                for item in original_plan:
                    target = item['target_id']
                    self.assertEqual((output/'frozen_inputs'/(target+'.in')).read_text(), item['input_script'])
                    self.assertEqual(digest((output/'frozen_inputs'/(target+'.in')).read_bytes()),
                                     manifest['frozen_input_sha256'][target])
                    self.assertEqual(digest((output/'frozen_inputs'/(target+'.dat')).read_bytes()),
                                     manifest['geometry_sha256'][target])
                    self.assertEqual(item['iterations'], 200)
                    self.assertEqual(item['stage_timeout_s'], 120)
                    self.assertEqual(item['setup_timeout_s'], 120)
                    self.assertEqual(item['finalization_timeout_s'], 120)
                observed.append(case)
                return case | {'target_state': 'not_attempted', 'accepted': False, 'CL': None, 'CD': None,
                               'high_precision_coefficients': None, 'steps': []}
            with self.pins(executable, content), patch.object(corrected, 'run_cell', side_effect=cell), \
                    patch('sys.stdout', new_callable=io.StringIO):
                summary = corrected.run_study(executable, output)
            self.assertEqual(observed, original_plan)
            self.assertEqual(summary['cells'], 16)
            self.assertEqual(summary['saved_targets'], 0)
            self.assertEqual(summary['training_gate'], 'blocked')
            self.assertEqual(summary['numerical_accuracy_gate'], 'unresolved')
            self.assertTrue(all(item['state'] == 'unresolved' for item in summary['comparisons']))
            self.assertEqual(len((output/'attempts.jsonl').read_text().splitlines()), 16)
            self.assertEqual(json.loads((output/'study_summary.json').read_text()), summary)

    def test_existing_output_file_or_directory_is_untouched(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for directory in (False, True):
                output = root/('directory' if directory else 'file')
                if directory:
                    output.mkdir()
                sentinel = output/'evidence.txt' if directory else output
                sentinel.write_bytes(b'original evidence')
                with patch.object(corrected, '_verified_build') as verify, \
                        patch.object(corrected, 'run_cell') as run, self.assertRaises(FileExistsError):
                    corrected.run_study(root/'unused.exe', output)
                self.assertEqual(sentinel.read_bytes(), b'original evidence')
                verify.assert_not_called()
                run.assert_not_called()

    def test_cli_defaults_select_separate_build_and_study(self):
        summary = {'cells': 16, 'saved_targets': 0, 'target_states': {}, 'step_states': {}}
        with patch('sys.argv', ['run_corrected_stability_study']), \
                patch.object(corrected, 'run_study', return_value=summary) as run, \
                patch('sys.stdout', new_callable=io.StringIO):
            corrected.main()
        run.assert_called_once_with(corrected.CORRECTED_EXECUTABLE, corrected.DEFAULT_OUTPUT)
        self.assertEqual(corrected.CORRECTED_EXECUTABLE.parts[-3:], ('source-builds', 'setup-dp-a-001', 'xfoil.exe'))
        self.assertEqual(corrected.DEFAULT_OUTPUT.parts[-3:], ('data', 'raw', 'stability-study-002'))


if __name__ == '__main__':
    unittest.main()
