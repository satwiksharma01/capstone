"""Fixed 2x2 solver-procedure comparisons; convergence does not establish accuracy."""

import argparse
import json
import math
import os
import platform
import re
import subprocess
import sys
import time
from collections import Counter
from decimal import Decimal
from pathlib import Path

from capstone.geometry import dat_text
from capstone.solver import parse_polar, validate_polar_settings
from tools.diagnostic_exports import measure_diagnostics, parse_diagnostics
from tools.run_diagnostic_study import (DIAGNOSTIC_EXECUTABLE, EXPECTED_DIAGNOSTIC_SHA256,
                                       _validate_export, _verified_build, coefficient_correspondence)
from tools.run_resolution_study import full_polar_point
from tools.run_solver_build_verification import digest, input_script, write_json


CHILD_ENVIRONMENT = {'GFORTRAN_UNBUFFERED_ALL': 'y'}
FATAL_TRANSCRIPT = r'not recognized|runtime error|bounds|overflow|headless XFOIL|IEEE_INVALID|IEEE_DIVIDE_BY_ZERO'
STOP_SCRIPT = 'PACC\n\nQUIT\n'


def stability_plan():
    cases = []
    for code, reynolds, alpha, panels, wake, refinement in (
            ('0008', 1_000_000, 10, 1600, 256, (.006, .014)),
            ('6208', 500_000, -4, 800, 256, (.005, .02)),
            ('6208', 500_000, -4, 1600, 128, (.005, .02)),
            ('2412', 1_000_000, 4, 1600, 512, (.005, .02))):
        for initialization in ('cold', 'angle_continuation'):
            for vacc in (.01, 0):
                case = {'purpose': 'solver_stability', 'build': 'diagnostic_dp', 'designation': code,
                        'reynolds': reynolds, 'alpha_deg': alpha, 'panels': panels, 'wake_token': str(wake),
                        'refinement': refinement, 'initialization': initialization, 'vacc': vacc,
                        'iterations': 200, 'stage_timeout_s': 120, 'setup_timeout_s': 120,
                        'finalization_timeout_s': 120, 'child_environment': CHILD_ENVIRONMENT}
                setup = input_script(case).split('\nPACC\n', 1)[0]+'\n'
                setup = setup.replace('\nOPER\n', '\nPSAV surface.txt\nOPER\n', 1)
                setup = setup.replace('\nXTR 1 1\n', f'\nXTR 1 1\nVACC {vacc:g}\n', 1)
                setup += '\nWDEF effective.def\nOPER\nDXPR before.txt\nPACC\npolar.txt\n\n'
                seeds = list(range(0, alpha, 1 if alpha > 0 else -1)) if initialization == 'angle_continuation' else []
                steps = []
                for index, angle in enumerate([*seeds, alpha], 1):
                    name = f'step_{index:03d}.txt'
                    steps.append({'step_id': f'step_{index:03d}', 'role': 'seed' if index <= len(seeds) else 'target',
                                  'alpha_deg': angle, 'diagnostic_file': name,
                                  'expected_saved_angles': [*seeds, alpha][:index],
                                  'input_script': f'ALFA {angle}\nDXPR {name}\n'})
                final = 'DUMP boundary_layer.txt\nCPWR pressure.txt\nDXPR cleared.txt\n'+STOP_SCRIPT
                case.update(setup_script=setup, steps=steps, finalization_script=final,
                            input_script=setup+''.join(s['input_script'] for s in steps)+final)
                case['target_id'] = digest(json.dumps(case, sort_keys=True).encode('ascii'))
                cases.append(case)
    assert len(cases) == len({c['target_id'] for c in cases}) == 16
    return cases


def effective_vacc(text, expected):
    matches = [line.split('|')[0].split() for line in text.splitlines()
               if '|' in line and line.split('|', 1)[1].split() == ['MAtype', 'Mach', 'Vaccel']]
    if len(matches) != 1 or len(matches[0]) != 3:
        raise ValueError('Missing or ambiguous Vaccel-labelled effective-settings record.')
    try:
        mode, mach, vacc = map(float, matches[0])
    except ValueError as error:
        raise ValueError('Invalid effective-settings values.') from error
    if mode != 1 or mach != 0 or not math.isfinite(vacc) or vacc != expected:
        raise ValueError('Effective VACC/Mach/mode does not match the frozen procedure.')
    return vacc


def wait_export(process, path, timeout_s):
    started = time.monotonic()
    while True:
        if path.is_file():
            content = path.read_bytes()
            if content.splitlines()[-1:] == [b'END']:
                return
        if process.poll() is not None:
            raise OSError(f'Solver exited with {process.returncode} before completing {path.name}.')
        if time.monotonic()-started >= timeout_s:
            raise subprocess.TimeoutExpired(process.args if hasattr(process, 'args') else [], timeout_s)
        time.sleep(.05)


def _polar_angles(text):
    lines = text.splitlines()
    header = next((i for i, line in enumerate(lines) if line.split()[:3] == ['alpha', 'CL', 'CD']), None)
    if header is None:
        raise ValueError('No recognizable XFOIL polar header.')
    rows = [line.split() for line in lines[header+1:] if line.split() and set(line.split()[0]) != {'-'}]
    if any(len(row) != 7 for row in rows):
        raise ValueError('Malformed saved polar row.')
    return [float(row[0].replace('D', 'E')) for row in rows]


def validate_step(directory, case, step, before):
    data = parse_diagnostics((directory/step['diagnostic_file']).read_text(encoding='ascii'))
    _validate_export(data, case | {'alpha_deg': step['alpha_deg']}, 'after', before)
    measurements = measure_diagnostics(data)
    text = (directory/'polar.txt').read_text(encoding='ascii')
    validate_polar_settings(text, case['designation'], case['reynolds'])
    point = parse_polar(text, step['alpha_deg'])
    saved = data['flags']['converged']
    if saved != (point is not None):
        raise ValueError('Current converged diagnostic and unique saved polar point disagree.')
    expected = step['expected_saved_angles'] if saved else step['expected_saved_angles'][:-1]
    observed = _polar_angles(text)
    if observed != expected:
        raise ValueError('Saved polar history does not match the completed frozen steps.')
    row = {'diagnostics': data, 'measurements': measurements, 'polar_fields': None,
           'high_precision_coefficients': None, 'coefficient_correspondence': None,
           'state': 'nonconverged', 'accepted': False, 'CL': None, 'CD': None}
    if saved:
        if (not data['flags']['flow_available'] or any(data['missing_flow'].values())
                or measurements['cp_identity_check'] is not True):
            raise ValueError('Converged current export lacks complete flow or fails the Mach0 Cp identity.')
        polar = full_polar_point(text, step['alpha_deg'])
        correspondence = coefficient_correspondence(data['coefficients'], polar)
        if correspondence['state'] != 'corresponds':
            raise ValueError('Current coefficients exceed saved polar print rounding.')
        row.update(state='saved', accepted=True, CL=point['CL'], CD=point['CD'],
                   polar_fields=polar, high_precision_coefficients=data['coefficients'],
                   coefficient_correspondence=correspondence)
    return row


def residual_history(text):
    history = []
    for match in re.finditer(r'^\s*(\d+)\s+rms:\s*(\S+)[^\n]*', text, re.M | re.I):
        try:
            value = float(match[2].replace('D', 'E'))
            value = value if math.isfinite(value) else None
        except ValueError:
            value = None
        history.append({'iteration': int(match[1]), 'rms_token': match[2], 'rms': value,
                        'line': match[0].strip()})
    return history


def run_cell(case, executable, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    geometry = dat_text(case['designation'], 81).encode('ascii')
    (output/'airfoil.dat').write_bytes(geometry)
    (output/'input.in').write_text(case['input_script'], encoding='ascii', newline='\n')
    write_json(output/'settings.json', case | {'geometry_sha256': digest(geometry), 'training_gate': 'blocked',
               'mach': 0, 'ncrit': 9, 'xtr': [1, 1], 'points_per_side': 81, 'wake_length_chords': 1,
               'reynolds_type': 1, 'mach_type': 1, 'refined_area_density_ratio': case.get('refined_area_density_ratio', 1),
               'timing_interpretation': 'Includes unbuffered I/O and watchdog polling; not a speed benchmark.'})
    result = {key: case[key] for key in ('target_id', 'designation', 'reynolds', 'alpha_deg', 'panels',
                                       'wake_token', 'initialization', 'vacc', 'iterations', 'stage_timeout_s')}
    result.update(target_state='not_attempted', accepted=False, CL=None, CD=None,
                  high_precision_coefficients=None, steps=[], setup_state='not_attempted',
                  finalization_state='not_attempted', return_code=None, error=None, effective_vacc=None,
                  before=None, cleared=None, right_censored=False, output_path=str(output))
    process = None
    started = time.monotonic()
    with (output/'solver.log').open('wb', buffering=0) as log, (output/'sent.in').open('w', encoding='ascii', newline='\n') as sent:
        def send(text):
            sent.write(text)
            sent.flush()
            process.stdin.write(text)
            process.stdin.flush()

        try:
            if (output/'xfoil.def').exists():
                raise ValueError('A fresh cell must not contain inherited xfoil.def settings.')
            process = subprocess.Popen([str(executable)], stdin=subprocess.PIPE, stdout=log,
                                       stderr=subprocess.STDOUT, text=True, cwd=output,
                                       env=os.environ | CHILD_ENVIRONMENT,
                                       creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            send(case['setup_script'])
            wait_export(process, output/'before.txt', case['setup_timeout_s'])
            if re.search(FATAL_TRANSCRIPT, (output/'solver.log').read_text(encoding='utf-8', errors='replace'), re.I):
                raise ValueError('Unsupported command or runtime/numerical/storage failure during setup.')
            result['effective_vacc'] = effective_vacc((output/'effective.def').read_text(encoding='ascii'), case['vacc'])
            before = parse_diagnostics((output/'before.txt').read_text(encoding='ascii'))
            _validate_export(before, case, 'before', None)
            result.update(before=before, setup_state='valid')
            for step in case['steps']:
                stage = {key: step[key] for key in ('step_id', 'role', 'alpha_deg', 'diagnostic_file')}
                stage.update(state='invalid', accepted=False, CL=None, CD=None, error=None,
                             right_censored=False, high_precision_coefficients=None,
                             diagnostics=None, measurements=None, polar_fields=None, coefficient_correspondence=None,
                             requested_iterations=case['iterations'], timeout_s=case['stage_timeout_s'])
                offset = (output/'solver.log').stat().st_size
                stage_started = time.monotonic()
                try:
                    send(step['input_script'])
                    wait_export(process, output/step['diagnostic_file'], case['stage_timeout_s'])
                    stage.update(validate_step(output, case, step, before))
                except subprocess.TimeoutExpired as error:
                    stage.update(state='timeout', right_censored=True, error=str(error))
                    process.kill()
                    process.wait()
                except (OSError, ValueError, UnicodeError) as error:
                    stage['error'] = str(error)
                end = (output/'solver.log').stat().st_size
                stage_text = (output/'solver.log').read_bytes()[offset:end].decode('utf-8', errors='replace')
                (output/(step['step_id']+'.log')).write_text(stage_text, encoding='utf-8', newline='\n')
                if re.search(FATAL_TRANSCRIPT, stage_text, re.I):
                    stage.update(state='invalid', accepted=False, CL=None, CD=None, high_precision_coefficients=None,
                                 error='Unsupported command or runtime/numerical/storage failure in current stage.')
                history = residual_history(stage_text)
                stage.update(elapsed_s=time.monotonic()-stage_started, log_byte_start=offset, log_byte_end=end,
                             residual_history=history, last_logged_iteration=history[-1]['iteration'] if history else None,
                             last_logged_rms=history[-1]['rms'] if history else None,
                             iteration_budget_completed=stage['state'] in ('saved', 'nonconverged') and bool(history)
                             and history[-1]['iteration'] == case['iterations'])
                result['steps'].append(stage)
                write_json(output/(step['step_id']+'.json'), stage)
                if step['role'] == 'target':
                    result['target_state'] = 'saved_target' if stage['accepted'] else stage['state']
                if not stage['accepted']:
                    break
            result['right_censored'] = any(s['right_censored'] for s in result['steps'])
            if process.poll() is None:
                successful = result['target_state'] == 'saved_target'
                send(case['finalization_script'] if successful else STOP_SCRIPT)
                process.stdin.close()
                process.wait(timeout=case['finalization_timeout_s'])
                if process.returncode != 0:
                    raise OSError(f'Solver finalization exited with {process.returncode}.')
                if successful:
                    cleared = parse_diagnostics((output/'cleared.txt').read_text(encoding='ascii'))
                    _validate_export(cleared, case, 'cleared', before)
                    result['cleared'] = cleared
                result['finalization_state'] = 'valid'
            else:
                result['finalization_state'] = 'process_already_stopped'
        except subprocess.TimeoutExpired as error:
            result['error'] = str(error)
            result['right_censored'] = True
            phase = 'setup_state' if result['setup_state'] != 'valid' else 'finalization_state'
            result[phase] = 'timeout'
        except (OSError, ValueError, UnicodeError) as error:
            result['error'] = str(error)
            result['setup_state' if result['setup_state'] != 'valid' else 'finalization_state'] = 'invalid'
        finally:
            if process is not None:
                if process.poll() is None:
                    process.kill()
                    process.wait()
                result['return_code'] = process.returncode
                if process.stdin is not None:
                    process.stdin.close()
    transcript = (output/'solver.log').read_text(encoding='utf-8', errors='replace')
    result['warnings'] = [line for line in transcript.splitlines() if re.search(
        r'warning|overflow|bounds|runtime error|not recognized|SETEXP|no convergence|IEEE_', line, re.I)]
    if result['target_state'] == 'saved_target':
        if result['finalization_state'] == 'valid' and not re.search(FATAL_TRANSCRIPT, transcript, re.I):
            target = result['steps'][-1]
            result.update(accepted=True, CL=target['CL'], CD=target['CD'],
                          high_precision_coefficients=target['high_precision_coefficients'])
        else:
            result['target_state'] = 'invalid'
    result['elapsed_s'] = time.monotonic()-started
    result['artifact_sha256'] = {p.name: digest(p.read_bytes()) for p in sorted(output.iterdir()) if p.is_file()}
    write_json(output/'result.json', result)
    return result


def summarize(rows):
    comparisons = []
    keys = sorted({(r['designation'], r['panels'], r['wake_token']) for r in rows})
    for key in keys:
        group = [r for r in rows if (r['designation'], r['panels'], r['wake_token']) == key]
        contrasts = [('vacc', mode, ('vacc', .01, 0), ('initialization', mode)) for mode in ('cold', 'angle_continuation')]
        contrasts += [('initialization', vacc, ('initialization', 'cold', 'angle_continuation'), ('vacc', vacc)) for vacc in (.01, 0)]
        for factor, fixed, (field, a, b), (fixed_field, fixed_value) in contrasts:
            pair = [next((r for r in group if r[field] == value and r[fixed_field] == fixed_value), None) for value in (a, b)]
            saved = all(r is not None and r['accepted'] and r['target_state'] == 'saved_target' for r in pair)
            comparisons.append({'designation': key[0], 'panels': key[1], 'wake_token': key[2],
                                'factor': factor, 'fixed': fixed, 'from': a, 'to': b,
                                'state': 'measured_procedure_difference' if saved else 'unresolved',
                                **{field+'_delta': float(Decimal(str(pair[1]['high_precision_coefficients'][field]))-
                                                        Decimal(str(pair[0]['high_precision_coefficients'][field])))
                                   if saved else None for field in ('CL', 'CD')},
                                'target_states': [r['target_state'] if r else 'missing_cell' for r in pair],
                                'interpretation': 'Whole numerical procedures; continuation VACC contrasts also include VACC-dependent seeds.'})
    return {'cells': len(rows), 'saved_targets': sum(r['accepted'] for r in rows),
            'target_states': dict(Counter(r['target_state'] for r in rows)),
            'step_states': dict(Counter(s['state'] for r in rows for s in r['steps'])),
            'comparisons': comparisons, 'numerical_error_bound': None,
            'numerical_accuracy_gate': 'unresolved', 'training_gate': 'blocked'}


def run_study(executable, output):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError(f'Experiment output must be a fresh directory: {output}')
    executable, manifest, build = _verified_build(executable, EXPECTED_DIAGNOSTIC_SHA256, True)
    cases = stability_plan()
    output.mkdir(parents=True, exist_ok=False)
    write_json(output/'study_plan.json', {'protocol_version': 1, 'cells': cases, 'child_environment': CHILD_ENVIRONMENT,
               'seed_failure_rule': 'Stop on first invalid, nonconverged or timed-out seed; target remains not_attempted.',
               'vacc_contrast': 'Fixed throughout each cell; continuation contrasts include VACC-dependent seed states.',
               'watchdogs': '120 seconds separately for setup, every ALFA/DXPR step and finalization.',
               'training_gate': 'blocked', 'numerical_accuracy_gate': 'unresolved'})
    sources, scripts, geometries = {}, {}, {}
    root = Path(__file__).resolve().parents[1]
    for path in sorted([*root.joinpath('capstone').glob('*.py'), *root.joinpath('tools').glob('*.py')]):
        relative, content = path.relative_to(root), path.read_bytes()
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
    write_json(output/'manifest.json', {'python': sys.version, 'platform': platform.platform(), 'build': build,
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
    parser.add_argument('--executable', type=Path, default=Path(DIAGNOSTIC_EXECUTABLE))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    summary = run_study(args.executable, args.output)
    print(json.dumps({k: summary[k] for k in ('cells', 'saved_targets', 'target_states', 'step_states')}, indent=2))


if __name__ == '__main__':
    main()
