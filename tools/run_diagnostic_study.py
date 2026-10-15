"""Fixed cold diagnostic study; saved outputs and identities do not establish accuracy."""

import argparse
import json
import math
import platform
import re
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

from tools.diagnostic_exports import measure_diagnostics, parse_diagnostics
from tools.run_resolution_study import full_polar_point
from tools.run_solver_build_verification import BUILDS, digest, input_script, run_attempt, write_json


EXPECTED_BASELINE_SHA256 = '9204eb821cda1755421a824db69d95d316286272b3112add496ae9bbaf753926'
EXPECTED_DIAGNOSTIC_SHA256 = '382d156d02b48928e748af2bfccb5b2fbef1839306cf004267f98a12599d4489'
DIAGNOSTIC_EXECUTABLE = 'tools/xfoil/source-builds/diagnostic-dp-a-002/xfoil.exe'
CONDITIONS = (('0008', 1_000_000, 10, (.006, .014)),
              ('2412', 1_000_000, 4, (.005, .02)),
              ('6208', 500_000, -4, (.005, .02)))


def diagnostic_plan():
    cases = []

    def add(purpose, build, condition, panels, wake, iterations=200):
        code, reynolds, alpha, refinement = condition
        case = {'purpose': purpose, 'build': build, 'designation': code, 'reynolds': reynolds,
                'alpha_deg': alpha, 'panels': panels, 'wake_token': str(wake), 'refinement': refinement,
                'target_type': 'ITER', 'iterations': iterations, 'timeout_s': 120,
                'initialization': 'cold'}
        script = input_script(case).replace('\nOPER\n', '\nPSAV surface.txt\nOPER\n', 1)
        script = script.replace('\nITER 200\n', f'\nITER {iterations}\n', 1)
        if build == 'diagnostic_dp':
            script = script.replace('\nPACC\npolar.txt\n', '\nDXPR before.txt\nPACC\npolar.txt\n', 1)
            script = script.replace(f'\nALFA {alpha}\n', f'\nALFA {alpha}\nDXPR after.txt\n', 1)
            script = script.replace('\nCPWR pressure.txt\n', '\nCPWR pressure.txt\nDXPR cleared.txt\n', 1)
        case['input_script'] = script
        case['target_id'] = digest(json.dumps(case, sort_keys=True).encode('ascii'))
        cases.append(case)

    for condition, panels, wake in ((CONDITIONS[0], 1600, 128), (CONDITIONS[1], 1600, 512),
                                   (CONDITIONS[2], 400, 128)):
        for build in ('controlled_dp', 'diagnostic_dp'):
            add('matched_control', build, condition, panels, wake)
    for condition, panels, wake in ((CONDITIONS[0], 1600, 256), (CONDITIONS[2], 800, 256),
                                   (CONDITIONS[2], 1600, 128)):
        for iterations in (200, 400):
            add('failed_case_followup', 'diagnostic_dp', condition, panels, wake, iterations)
    assert len(cases) == len({case['target_id'] for case in cases}) == 12
    return cases


def _close(actual, expected):
    return math.isfinite(actual) and abs(actual-expected) <= 64*sys.float_info.epsilon*max(1, abs(expected))


def _validate_export(data, case, phase, before):
    if data['counts']['surface'] != case['panels'] or data['counts']['requested_wake'] != int(case['wake_token']):
        raise ValueError('Diagnostic surface/requested wake count does not match the frozen case.')
    expected = {'reynolds': case['reynolds'], 'mach': 0, 'ncrit_top': 9, 'ncrit_bottom': 9,
                'xtr_top': 1, 'xtr_bottom': 1}
    if any(not _close(data['requested'][key], value) for key, value in expected.items()):
        raise ValueError('Requested diagnostic settings do not match the frozen case.')
    if phase == 'before':
        if data['flags']['ready'] or data['counts']['wake'] != 0:
            raise ValueError('Cold pre-solve export contains current-call or wake state.')
    elif phase == 'after':
        solved = data['solved']
        if not data['flags']['ready'] or solved is None:
            raise ValueError('Post-ALFA export has no current-call provenance.')
        expected = {'alpha_deg': case['alpha_deg'], 'reynolds': case['reynolds'], 'mach': 0, 'qinf': 1}
        if any(not _close(solved[key], value) for key, value in expected.items()):
            raise ValueError('Solved diagnostic settings do not match the current ALFA case.')
        if data['counts']['wake'] != int(case['wake_token']):
            raise ValueError('Solved wake count does not match the frozen case.')
    elif data['flags']['ready'] or data['solved'] is not None or data['residual'] is not None:
        raise ValueError('Intervening commands did not invalidate current-call diagnostic state.')
    if phase != 'after' and (data['coefficients'] is not None or data['sflow'] or data['wflow']):
        raise ValueError('Unavailable diagnostic state contains coefficients or flow.')
    if before is not None and phase != 'before':
        if data['geometry'] != before['geometry'] or data['panels'] != before['panels']:
            raise ValueError('Surface geometry changed between diagnostic exports.')


def coefficient_correspondence(coefficients, polar):
    fields = (('CL', 'CL', .0001), ('CD', 'CD', .00001), ('CDp', 'CDp', .00001),
              ('CM', 'CM', .0001), ('top_xtr', 'Top_Xtr', .0001), ('bot_xtr', 'Bot_Xtr', .0001))
    checks = {}
    for high, printed, quantum in fields:
        actual, observed = coefficients[high], polar[printed]
        allowance = quantum/2 + 64*sys.float_info.epsilon*max(1, abs(actual), abs(observed))
        checks[high] = {'full_precision': actual, 'polar_value': observed, 'print_quantum': quantum,
                        'absolute_difference': abs(actual-observed), 'allowance': allowance,
                        'within_print_rounding': abs(actual-observed) <= allowance}
    return {'state': 'corresponds' if all(v['within_print_rounding'] for v in checks.values()) else 'mismatch',
            'fields': checks, 'interpretation': 'Output correspondence within printing and binary64 roundoff only.'}


def annotate_attempt(row, case, directory):
    row.update(requested_iterations=case['iterations'], requested_timeout_s=case['timeout_s'],
               diagnostic_state='not_requested', before=None, after=None, cleared=None,
               diagnostic_errors={}, diagnostic_measurements=None, high_precision_coefficients=None,
               coefficient_correspondence=None, polar_fields=None, flow_quality='unavailable',
               last_logged_iteration=None, last_logged_rms=None, last_logged_rms_token=None,
               last_logged_residual_line=None, iteration_budget_completed=False)
    transcript = (directory / 'solver.log').read_text(encoding='utf-8', errors='replace')
    residuals = list(re.finditer(r'^\s*(\d+)\s+rms:\s*(\S+)[^\n]*', transcript, re.M | re.I))
    if residuals:
        last = residuals[-1]
        row['last_logged_iteration'] = int(last.group(1))
        row['last_logged_rms_token'] = last.group(2)
        row['last_logged_residual_line'] = last.group(0).strip()
        try:
            value = float(last.group(2).replace('D', 'E'))
            row['last_logged_rms'] = value if math.isfinite(value) else None
        except ValueError:
            pass
    row['iteration_budget_completed'] = (row['run_state'] != 'timeout'
                                         and row['last_logged_iteration'] == case['iterations'])
    row['right_censored'] = row['run_state'] == 'timeout'
    row['distribution_warning'] = bool(re.search(r'SETEXP|paneling convergence failed', transcript, re.I))
    if row['accepted']:
        try:
            row['polar_fields'] = full_polar_point((directory / 'polar.txt').read_text(), case['alpha_deg'])
        except (OSError, ValueError, UnicodeError) as error:
            row['diagnostic_errors']['polar'] = str(error)
    if case['build'] == 'diagnostic_dp':
        missing = []
        for phase in ('before', 'after', 'cleared'):
            path = directory / (phase + '.txt')
            if not path.is_file():
                missing.append(phase)
                continue
            try:
                data = parse_diagnostics(path.read_text(encoding='ascii'))
                _validate_export(data, case, phase, row['before'])
                row[phase] = data
            except (OSError, ValueError, UnicodeError) as error:
                row['diagnostic_errors'][phase] = str(error)
        row['missing_diagnostic_exports'] = missing
        row['diagnostic_state'] = ('invalid' if row['diagnostic_errors'] else
                                   'partial' if missing and any(row[p] is not None for p in ('before', 'after', 'cleared')) else
                                   'missing' if missing else 'valid')
        after = row['after']
        if after is not None:
            try:
                row['diagnostic_measurements'] = measure_diagnostics(after)
                if after['flags']['flow_available'] and row['diagnostic_measurements']['cp_identity_check'] is False:
                    row['diagnostic_errors']['cp_identity'] = 'Mach0 Cp identity exceeds the floating-point allowance.'
                    row['diagnostic_state'] = 'invalid'
            except (ValueError, OverflowError, ZeroDivisionError) as error:
                row['diagnostic_errors']['measurement'] = str(error)
                row['diagnostic_state'] = 'invalid'
            if after['flags']['flow_available']:
                row['flow_quality'] = 'partial' if any(after['missing_flow'].values()) else 'complete'
            if after['flags']['converged'] and not row['accepted']:
                row['diagnostic_errors']['acceptance_provenance'] = 'Converged diagnostic export has no accepted legacy target.'
                row['diagnostic_state'] = 'invalid'
            if after['flags']['converged'] and row['accepted'] and row['polar_fields'] is not None:
                row['high_precision_coefficients'] = after['coefficients']
                row['coefficient_correspondence'] = coefficient_correspondence(after['coefficients'], row['polar_fields'])
                if row['coefficient_correspondence']['state'] != 'corresponds':
                    row['diagnostic_errors']['coefficient_correspondence'] = 'Full-precision coefficients exceed polar print rounding.'
                    row['diagnostic_state'] = 'invalid'
    return row


def summarize(rows):
    matched = []
    keys = sorted({(r['designation'], r['panels'], r['wake_token']) for r in rows if r['purpose'] == 'matched_control'})
    for code, panels, wake in keys:
        group = {r['build']: r for r in rows if r['purpose'] == 'matched_control'
                 and (r['designation'], r['panels'], r['wake_token']) == (code, panels, wake)}
        old, new = group.get('controlled_dp'), group.get('diagnostic_dp')
        valid = old is not None and new is not None and all(r['accepted'] and r['polar_fields'] is not None for r in (old, new))
        checks = {'polar_fields_exact': None, 'pressure_bytes_exact': None, 'surface_bytes_exact': None}
        if valid:
            checks['polar_fields_exact'] = old['polar_fields'] == new['polar_fields']
            for artifact, key in (('pressure.txt', 'pressure_bytes_exact'), ('surface.txt', 'surface_bytes_exact')):
                a, b = (r['artifact_sha256'].get(artifact) for r in (old, new))
                checks[key] = a == b if a is not None and b is not None else None
        state = 'unresolved' if any(v is None for v in checks.values()) else 'exact_match' if all(checks.values()) else 'different'
        matched.append({'designation': code, 'panels': panels, 'wake_token': wake, 'state': state, **checks,
                        'interpretation': 'Matched saved-output noninterference only; no numerical accuracy claim.'})
    comparisons = []
    keys = sorted({(r['designation'], r['panels'], r['wake_token']) for r in rows if r['purpose'] == 'failed_case_followup'})
    for code, panels, wake in keys:
        group = sorted((r for r in rows if r['purpose'] == 'failed_case_followup'
                        and (r['designation'], r['panels'], r['wake_token']) == (code, panels, wake)),
                       key=lambda r: r['requested_iterations'])
        censored = any(r['right_censored'] for r in group)
        saved = len(group) == 2 and all(r['accepted'] and r['run_state'] == 'success' for r in group)
        comparisons.append({'designation': code, 'panels': panels, 'wake_token': wake,
                            'state': 'saved_both_budgets' if saved and not censored else 'unresolved',
                            'right_censored': censored,
                            **{field+'_delta': float(Decimal(str(group[1][field]))-Decimal(str(group[0][field])))
                               if saved and not censored else None for field in ('CL', 'CD')},
                            'observations': [{'iterations_requested': r['requested_iterations'], 'run_state': r['run_state'],
                                              'accepted': r['accepted'], 'last_logged_iteration': r['last_logged_iteration'],
                                              'last_logged_rms': r['last_logged_rms'],
                                              'iteration_budget_completed': r['iteration_budget_completed']} for r in group],
                            'interpretation': 'Requested ITER is a limit; wall-clock censored runs do not isolate an iteration-budget effect.'})
    diagnostics = []
    for row in rows:
        if row['build'] != 'diagnostic_dp':
            continue
        measurements = row['diagnostic_measurements']
        diagnostics.append({'target_id': row['target_id'], 'designation': row['designation'], 'panels': row['panels'],
                            'wake_token': row['wake_token'], 'iterations_requested': row['requested_iterations'],
                            'diagnostic_state': row['diagnostic_state'], 'flow_quality': row['flow_quality'],
                            'geometry_before': row['before']['geometry'] if row['before'] is not None else None,
                            'residual': row['after']['residual'] if row['after'] is not None else None,
                            'wake': measurements['wake'] if measurements else None,
                            'transition_windows': measurements['transition_windows'] if measurements else None,
                            'cp_identity_check': measurements['cp_identity_check'] if measurements else None,
                            'coefficient_correspondence': row['coefficient_correspondence']})
    return {'attempted': len(rows), 'saved_targets': sum(r['accepted'] for r in rows),
            'run_states': dict(Counter(r['run_state'] for r in rows)), 'matched_controls': matched,
            'iteration_comparisons': comparisons, 'diagnostics': diagnostics,
            'numerical_error_bound': None, 'numerical_accuracy_gate': 'unresolved', 'training_gate': 'blocked'}


def _verified_build(path, expected, diagnostic):
    path = Path(path).resolve(strict=True)
    actual = digest(path.read_bytes())
    if actual != expected:
        raise ValueError('Solver hash does not match the reviewed diagnostic-study build.')
    manifest_path = path.with_name('manifest.json')
    try:
        content = manifest_path.read_bytes()
        manifest = json.loads(content)
    except (OSError, ValueError) as error:
        raise ValueError('Required solver build manifest is unavailable or invalid.') from error
    if (manifest.get('state') != 'success' or manifest.get('executable_sha256') != actual
            or manifest.get('precision') != 'double' or manifest.get('bounds_check') is not True
            or manifest.get('resolution_controls') is not True
            or manifest.get('diagnostics', False) is not diagnostic
            or diagnostic and manifest.get('diagnostic_schema_version') != 1):
        raise ValueError('Solver build manifest does not establish the reviewed build contract.')
    return path, content, {'path': str(path), 'sha256': actual, 'build_manifest_sha256': digest(content)}


def run_study(baseline, diagnostic, output):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError(f'Experiment output must be a fresh directory: {output}')
    checked = {'controlled_dp': _verified_build(baseline, EXPECTED_BASELINE_SHA256, False),
               'diagnostic_dp': _verified_build(diagnostic, EXPECTED_DIAGNOSTIC_SHA256, True)}
    cases = diagnostic_plan()
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / 'study_plan.json', {'protocol_version': 1, 'target_attempts': len(cases), 'targets': cases,
               'training_gate': 'blocked', 'numerical_accuracy_gate': 'unresolved',
               'interpretation': 'Fixed cold matched controls and censored iteration followups; no training release.'})
    hashes, input_hashes = {}, {}
    source_root = Path(__file__).resolve().parents[1]
    for path in sorted([*source_root.joinpath('capstone').glob('*.py'), *source_root.joinpath('tools').glob('*.py')]):
        relative = path.relative_to(source_root)
        content = path.read_bytes()
        target = output / 'source_snapshot' / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        hashes[relative.as_posix()] = digest(content)
    (output / 'frozen_inputs').mkdir()
    for case in cases:
        content = case['input_script'].encode('ascii')
        (output / 'frozen_inputs' / (case['target_id'] + '.in')).write_bytes(content)
        input_hashes[case['target_id']] = digest(content)
    (output / 'build_manifests').mkdir()
    for name, (_, content, _) in checked.items():
        (output / 'build_manifests' / (name + '.json')).write_bytes(content)
    write_json(output / 'manifest.json', {'python': sys.version, 'platform': platform.platform(),
               'builds': {name: value[2] for name, value in checked.items()},
               'plan_sha256': digest((output / 'study_plan.json').read_bytes()),
               'source_sha256': hashes, 'frozen_input_sha256': input_hashes})
    rows = []
    with (output / 'attempts.jsonl').open('w', encoding='utf-8', newline='\n') as stream:
        for index, case in enumerate(cases, 1):
            directory = output / f'case_{index:04d}'
            row = run_attempt(case, checked[case['build']][0], directory,
                              iterations=case['iterations'], timeout_s=case['timeout_s'])
            annotate_attempt(row, case, directory)
            write_json(directory / 'diagnostic_result.json', row)
            rows.append(row)
            stream.write(json.dumps(row, allow_nan=False) + '\n')
            stream.flush()
            print(f"{index}/{len(cases)} {case['designation']} N{case['panels']} WN{case['wake_token']} "
                  f"ITER{case['iterations']}: {row['run_state']}, diagnostics {row['diagnostic_state']}", flush=True)
    summary = summarize(rows)
    write_json(output / 'study_summary.json', summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path, default=Path(BUILDS['controlled_dp']))
    parser.add_argument('--diagnostic', type=Path, default=Path(DIAGNOSTIC_EXECUTABLE))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    summary = run_study(args.baseline, args.diagnostic, args.output)
    print(json.dumps({key: summary[key] for key in ('attempted', 'saved_targets', 'run_states',
                                                   'matched_controls', 'iteration_comparisons')}, indent=2))


if __name__ == '__main__':
    main()
