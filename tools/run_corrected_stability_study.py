"""Repeat the frozen 16-cell stability protocol with the corrected diagnostic solver.

Run from the repository root with python -m tools.run_corrected_stability_study.
Convergence and procedure differences do not establish numerical accuracy.
"""

import argparse
import json
import platform
import sys
from pathlib import Path

from capstone.geometry import dat_text
from tools.run_diagnostic_study import _verified_build
from tools.run_solver_build_verification import digest, write_json
from tools.run_stability_study import CHILD_ENVIRONMENT, run_cell, stability_plan, summarize


ROOT = Path(__file__).resolve().parents[1]
CORRECTED_EXECUTABLE = ROOT/'tools/xfoil/source-builds/setup-dp-a-001/xfoil.exe'
DEFAULT_OUTPUT = ROOT/'data/raw/stability-study-002'
EXPECTED_CORRECTED_SHA256 = '95be5ecad18cc99e92977ee0f024cd4776b77f74a840adc0579635030e8d2efc'
EXPECTED_CORRECTED_MANIFEST_SHA256 = '17bc9d4a301b7e65c31766a7193ed28b16cf886ac7cbf2c62b69b11ed5bdf4a9'
PROVENANCE_FIELDS = ('source_archive_sha256', 'source_patched_sha256', 'patch_driver_sha256',
                     'diagnostic_patch_driver_sha256', 'plotting_patch_driver_sha256', 'build_driver_sha256',
                     'resolution_patch', 'diagnostic_patch', 'plotting_patch')


def run_study(executable, output):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError(f'Experiment output must be a fresh directory: {output}')
    executable, manifest, build = _verified_build(executable, EXPECTED_CORRECTED_SHA256, True)
    if digest(manifest) != EXPECTED_CORRECTED_MANIFEST_SHA256:
        raise ValueError('Corrected solver build manifest hash does not match the reviewed freeze.')
    provenance = json.loads(manifest)
    probe = provenance.get('precision_probe', {})
    if (provenance.get('headless_plot_fix') is not True
            or probe.get('real_bits') != 64 or probe.get('double_precision_bits') != 64):
        raise ValueError('Corrected solver manifest must establish the plotting fix and 64-bit precision probe.')
    corrected_provenance = {key: provenance[key] for key in PROVENANCE_FIELDS}
    cases = stability_plan()
    output.mkdir(parents=True, exist_ok=False)
    write_json(output/'study_plan.json', {'protocol_version': 1, 'study_id': 'stability-study-002',
               'cells': cases, 'child_environment': CHILD_ENVIRONMENT,
               'seed_failure_rule': 'Stop on first invalid, nonconverged or timed-out seed; target remains not_attempted.',
               'vacc_contrast': 'Fixed throughout each cell; continuation contrasts include VACC-dependent seed states.',
               'watchdogs': '120 seconds separately for setup, every ALFA/DXPR step and finalization.',
               'training_gate': 'blocked', 'numerical_accuracy_gate': 'unresolved'})
    sources, scripts, geometries = {}, {}, {}
    for path in sorted([*ROOT.joinpath('capstone').glob('*.py'), *ROOT.joinpath('tools').glob('*.py')]):
        relative, content = path.relative_to(ROOT), path.read_bytes()
        target = output/'source_snapshot'/relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        sources[relative.as_posix()] = digest(content)
    (output/'frozen_inputs').mkdir()
    for case in cases:
        content = case['input_script'].encode('ascii')
        geometry = dat_text(case['designation'], 81).encode('ascii')
        (output/'frozen_inputs'/(case['target_id']+'.in')).write_bytes(content)
        (output/'frozen_inputs'/(case['target_id']+'.dat')).write_bytes(geometry)
        scripts[case['target_id']], geometries[case['target_id']] = digest(content), digest(geometry)
    (output/'build_manifest.json').write_bytes(manifest)
    write_json(output/'manifest.json', {'study_id': 'stability-study-002', 'python': sys.version,
               'platform': platform.platform(), 'build': build, 'corrected_build_provenance': corrected_provenance,
               'child_environment': CHILD_ENVIRONMENT, 'source_sha256': sources, 'frozen_input_sha256': scripts,
               'geometry_sha256': geometries, 'plan_sha256': digest((output/'study_plan.json').read_bytes())})
    rows = []
    with (output/'attempts.jsonl').open('w', encoding='utf-8', newline='\n') as stream:
        for index, case in enumerate(cases, 1):
            row = run_cell(case, executable, output/f'case_{index:04d}')
            rows.append(row)
            stream.write(json.dumps(row, allow_nan=False)+'\n')
            stream.flush()
            print(f"{index}/{len(cases)} {case['designation']} N{case['panels']} WN{case['wake_token']} "
                  f"{case['initialization']} VACC{case['vacc']:g}: {row['target_state']}", flush=True)
    summary = summarize(rows)
    write_json(output/'study_summary.json', summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--executable', type=Path, default=CORRECTED_EXECUTABLE)
    parser.add_argument('--output', type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    summary = run_study(args.executable, args.output)
    print(json.dumps({key: summary[key] for key in ('cells', 'saved_targets', 'target_states', 'step_states')}, indent=2))


if __name__ == '__main__':
    main()
