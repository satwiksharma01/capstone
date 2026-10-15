"""Controlled surface/wake sensitivity; no error-bound or training release."""

import argparse
import json
import platform
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

from capstone.solver import parse_polar
from tools.run_solver_build_verification import BUILDS, digest, input_script, run_attempt, write_json


EXPECTED_SOLVER_SHA256 = '9204eb821cda1755421a824db69d95d316286272b3112add496ae9bbaf753926'
SURFACE_LEVELS = (200, 400, 800, 1600)
WAKE_LEVELS = (16, 32, 64, 128, 256, 512)
CONDITIONS = (('0008', 1_000_000, 10, (.006, .014)),
              ('2412', 1_000_000, 4, (.005, .02)),
              ('6208', 500_000, -4, (.005, .02)))


def resolution_plan():
    cases = []
    for code, reynolds, alpha, refinement in CONDITIONS:
        coordinates = [(n, w) for w in (128, 256) for n in SURFACE_LEVELS]
        coordinates += [(1600, w) for w in WAKE_LEVELS if w not in (128, 256)]
        for panels, wake in coordinates:
            case = {'purpose': 'resolution_sensitivity', 'build': 'controlled_dp',
                    'designation': code, 'reynolds': reynolds, 'alpha_deg': alpha,
                    'panels': panels, 'wake_token': str(wake), 'refinement': refinement}
            case['input_script'] = input_script(case).replace('\nOPER\n', '\nPSAV surface.txt\nOPER\n', 1)
            case['target_id'] = digest(json.dumps(case, sort_keys=True).encode())
            cases.append(case)
    assert len(cases) == len({case['target_id'] for case in cases}) == 36
    return cases


def full_polar_point(text, alpha):
    if parse_polar(text, alpha) is None:
        raise ValueError('No saved target for transition diagnostics.')
    lines = text.splitlines()
    header = next(i for i, line in enumerate(lines) if line.split()[:3] == ['alpha', 'CL', 'CD'])
    for line in lines[header + 1:]:
        fields = line.split()
        if len(fields) != 7 or set(fields[0]) == {'-'}:
            continue
        values = [float(v.replace('D', 'E')) for v in fields]
        if abs(values[0] - alpha) <= .00051:
            return dict(zip(('alpha', 'CL', 'CD', 'CDp', 'CM', 'Top_Xtr', 'Bot_Xtr'), values))
    raise ValueError('Target row disappeared after polar validation.')


def summarize_series(rows, variable):
    rows = sorted(rows, key=lambda r: int(r[variable]))
    changes = []
    for coarse, fine in zip(rows, rows[1:]):
        valid = all(r['accepted'] and r['measurement_state'] == 'valid' for r in (coarse, fine))
        change = {'coarse': int(coarse[variable]), 'fine': int(fine[variable]),
                  'comparison_state': 'measured_sensitivity' if valid else 'unresolved',
                  'distribution_warning': any(r.get('distribution_warning', False) for r in (coarse, fine)),
                  'CL_delta': None, 'CD_delta': None}
        if valid:
            for field in ('CL', 'CD'):
                change[field + '_delta'] = float(Decimal(str(fine[field])) - Decimal(str(coarse[field])))
        changes.append(change)
    return {'levels': [{'level': int(r[variable]), 'run_state': r.get('run_state'),
                        'measurement_state': r['measurement_state'],
                        'distribution_warning': r.get('distribution_warning', False), 'CL': r['CL'], 'CD': r['CD']}
                       for r in rows],
            'complete': bool(rows) and all(r['accepted'] and r['measurement_state'] == 'valid' for r in rows),
            'complete_interpretation': 'Saved targets and exports only; not mesh quality or accuracy.',
            'mesh_quality': 'unresolved',
            'adjacent_changes': changes, 'output_difference_rounding_radius': {'CL': .0001, 'CD': .00001},
            'numerical_error_bound': None}


def run_study(executable, output):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError(f'Experiment output must be a fresh directory: {output}')
    executable = Path(executable).resolve(strict=True)
    if digest(executable.read_bytes()) != EXPECTED_SOLVER_SHA256:
        raise ValueError('Solver hash does not match the reviewed controlled003 build.')
    output.mkdir(parents=True, exist_ok=False)
    cases = resolution_plan()
    plan = {'protocol_version': 1, 'target_attempts': len(cases), 'targets': cases,
            'surface_levels': SURFACE_LEVELS, 'surface_wake_counts': [128, 256],
            'wake_levels': WAKE_LEVELS, 'wake_surface_nodes': 1600,
            'mach': 0, 'ncrit': 9, 'xtr': [1, 1], 'iterations': 200, 'timeout_s': 60,
            'geometry_points_per_side': 81, 'initialization': 'cold', 'wake_length_chords': 1,
            'training_gate': 'blocked', 'numerical_accuracy_gate': 'unresolved',
            'interpretation': 'One-factor setting sweeps with surface/wake coupling measured; not independent error components.',
            'coupling': 'First wake spacing derives from terminal surface intervals; wake shape also follows the inviscid field.',
            'wake_mesh': 'Fixed first interval and redistributed later intervals; count ratios are not uniform spacing ratios.',
            'distribution_failure': 'SETEXP warning continues the last Newton iterate; no fallback or endpoint enforcement.',
            'coordinate_limit': 'Operative fitted CHORD/LE are not exported. Raw wake span is measured; exact length residual and normalized transition windows remain unresolved.',
            'sources': ['https://www.grc.nasa.gov/www/wind/valid/tutorial/spatconv.html',
                        'https://web.mit.edu/drela/Public/web/xfoil/xfoil_doc.txt'],
            'deferred': ['coordinate/spline sensitivity', 'iteration sensitivity', 'full-domain stability',
                         'justified per-case error bounds and frozen acceptance criteria', 'physical validation']}
    write_json(output / 'study_plan.json', plan)
    root = Path(__file__).resolve().parents[1]
    files = [*root.joinpath('capstone').glob('*.py'), Path(__file__),
             root / 'tools/run_solver_build_verification.py', root / 'tools/resolution_metrics.py',
             root / 'tools/build_xfoil.py', root / 'tools/patch_resolution.py']
    hashes = {}
    for path in sorted(files):
        if not path.is_file():
            raise FileNotFoundError(f'Missing research source: {path}')
        relative = path.relative_to(root)
        target = output / 'source_snapshot' / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        content = path.read_bytes()
        target.write_bytes(content)
        hashes[relative.as_posix()] = digest(content)
    build_manifest = executable.with_name('manifest.json')
    write_json(output / 'manifest.json', {'started_utc': datetime.now(timezone.utc).isoformat(),
               'python': sys.version, 'platform': platform.platform(), 'solver_path': str(executable),
               'solver_sha256': EXPECTED_SOLVER_SHA256,
               'build_manifest_sha256': digest(build_manifest.read_bytes()) if build_manifest.is_file() else None,
               'plan_sha256': digest((output / 'study_plan.json').read_bytes()), 'source_sha256': hashes})
    results = []
    with (output / 'attempts.jsonl').open('w', encoding='utf-8', newline='\n') as stream:
        for index, case in enumerate(cases, 1):
            directory = output / f'case_{index:04d}'
            result = run_attempt(case, executable, directory)
            row = result | {'measurement_state': 'unconverged', 'measurement_error': None,
                            'distribution_warning': False, 'measurements': None, 'polar_fields': None}
            transcript = (directory / 'solver.log').read_text(encoding='utf-8', errors='replace')
            row['distribution_warning'] = bool(re.search(r'Convergence failed\.\s*Continuing anyway', transcript, re.I))
            if result['accepted']:
                try:
                    from tools.resolution_metrics import measure_exports
                    row['polar_fields'] = full_polar_point((directory / 'polar.txt').read_text(encoding='utf-8'), case['alpha_deg'])
                    row['measurements'] = measure_exports(directory, case['panels'], int(case['wake_token']), row['polar_fields'])
                    row['measurement_state'] = 'valid'
                except (OSError, ValueError, UnicodeError) as error:
                    row.update(measurement_state='invalid', measurement_error=str(error))
            write_json(directory / 'resolution.json', row)
            results.append(row)
            stream.write(json.dumps(row, allow_nan=False) + '\n')
            stream.flush()
            print(f"{index}/{len(cases)} {case['designation']} N{case['panels']} WN{case['wake_token']}: "
                  f"{row['run_state']}, exports {row['measurement_state']}", flush=True)
    families = {}
    for code, reynolds, alpha, _ in CONDITIONS:
        group = [r for r in results if r['designation'] == code]
        for wake in (128, 256):
            families[f'{code}-surface-WN{wake}'] = summarize_series([r for r in group if int(r['wake_token']) == wake], 'panels')
        families[f'{code}-wake-N1600'] = summarize_series([r for r in group if r['panels'] == 1600], 'wake_token')
    summary = {'attempted': len(results), 'saved_targets': sum(r['accepted'] for r in results),
               'valid_exports': sum(r['measurement_state'] == 'valid' for r in results),
               'run_states': dict(Counter(r['run_state'] for r in results)),
               'measurement_states': dict(Counter(r['measurement_state'] for r in results)),
               'distribution_warnings': sum(r['distribution_warning'] for r in results),
               'families': families, 'numerical_error_bound': None,
               'numerical_accuracy_gate': 'unresolved', 'training_gate': 'blocked'}
    write_json(output / 'study_summary.json', summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--xfoil', type=Path, default=Path(BUILDS['controlled_dp']))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    summary = run_study(args.xfoil, args.output)
    print(json.dumps({k: v for k, v in summary.items() if k != 'families'}, indent=2))


if __name__ == '__main__':
    main()
