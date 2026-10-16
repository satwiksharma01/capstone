# Plan: confirm and correct the headless plotting setup fault

Date: 2026-10-16. Request: confirm and fix the suspected setup division before further accuracy work.

## Scope and evidence

The prior trap run stopped before the requested panel/VACC/ALFA settings. Its address mapping points to GETWINSIZE, but live operand values were not observed. This plan treats the division's cause as a hypothesis until measured. Preserve the pinned source archive, A002 executable, old results, and failed probes. No training or numerical-accuracy release is authorized by a setup fix.

Ponytail and Karpathy guide surgical changes and explicit assumptions. Relevant agent-skills cover planning, debugging, TDD, Git, and review. Graphify is navigation evidence; its currently stale map cannot establish new source behavior. No dependency installation or graphical backend replacement is needed.

## Ordered tasks and verification

### 1. Confirm the runtime cause (small)
- Read PLINITIALIZE/PLOPEN/gw_setup/gw_init/GETWINSIZE and their callers.
- Add temporary observation immediately before the suspected divide in a separate source/build copy. Capture device flags, pixel dimensions, scale, and initialized page/window dimensions with zero trapping enabled.
- Replay the original setup input and geometry, then retain source/object/build/input/log hashes.
- Acceptance: an observed state and trapped phase explain the failure; source-location inference alone is insufficient. If the observation disagrees, revise the hypothesis before patching.
- Depends on: none. Evidence under a fresh data/raw/setup-fix-001 directory; original evidence remains unchanged.

### 2. Reproduce and fix the shared query (medium)
- Write a compiled regression that exercises actual archived plotting routines in output-disabled mode and checks finite dimensions against the initialized page dimensions. Show it failing before the fix.
- Verify a separate initialized graphical-state case keeps the existing pixel/scale conversion.
- If confirmed, handle the absence of a graphics window explicitly in the shared window-size query. Do not insert an arbitrary denominator, suppress warnings, change aerodynamic equations, or weaken acceptance.
- Keep the correction as an exact-source guarded optional research-build patch, recorded in the manifest; preserve baseline reproduction.
- Acceptance: regression fails before and passes after; graphical-path behavior preserved; unexpected source is rejected before writes.
- Likely files: tools/patch_plotting.py, tests/test_plotting_patch.py, tools/build_xfoil.py, tests/test_solver_build.py.
- Depends on: task 1.

### Checkpoint: confirmed cause and focused regression
- Cause supported by measured runtime state and archived source.
- Minimal source delta reviewed; no tolerance or rejection rule changed.

### 3. Build and verify reproducibility (small)
- Build the corrected REAL64/DOUBLE64, bounds-checked diagnostic solver from the same pinned archive/toolchain and unchanged numerical flags.
- Independently repeat the corrected build and compare executable hashes. Build a separately identified zero-trap probe for fault checks.
- Acceptance: manifests identify the plotting patch and driver; precision/capacities preserved; original numerical source hashes unchanged apart from the one plotting query; repeated corrected executable hashes match.
- Depends on: task 2. Compiler/build scripts and logs are retained as evidence.

### 4. Check matching solver paths (medium)
- First verify setup-only input succeeds with zero trapping. Then replay the exact previous cold export-isolation representative under the corrected trap build to check for later exceptions.
- Compare corrected untrapped procedures against the six previously saved target-call procedures using unchanged geometry, settings, per-call watchdogs, and validation rules. Retain all stages and failures. Include one previously nonconverged difficult case as a failure-path control.
- Acceptance: setup fault no longer occurs, every further exception stays visible and rejected, and saved polar/current diagnostics/operative geometry/pressure comparisons are reported exactly. Unknown or missing outputs remain unknown. Do not pool these additive checks into the original study.
- If a later trap is found, preserve and localize it; do not claim all solver arithmetic has been fixed or automatically broaden the source patch.
- Depends on: task 3. No new production API or acceptance rule is required.

### 5. Review and record (small)
- Run focused tests after behavior edits and the full existing suite once after final edits.
- Review source diff, build identities, paired evidence, and limits. Update a dedicated report, HANDOFF, and Obsidian status/milestone/finding; record a local checkpoint without push.
- Refresh the code map only after final code changes, preserving its integrity guards; report any remaining stale coverage honestly.
- Acceptance: tests and checks recorded, all original failures preserved, setup-fix scope distinguished from unresolved aerodynamic accuracy and physical validation.
- Depends on: task 4.

## Risks and decisions

- G_SCALE may be unset because graphical initialization is intentionally skipped when output is disabled; this is a hypothesis requiring direct measurement.
- Changing compiler flags can expose an earlier or different exception. Trap and ordinary builds remain separate and fully identified.
- Finite plotting dimensions do not establish lift/drag accuracy. Stable mesh/iteration families, geometry sensitivity, justified local uncertainty, and frozen numerical criteria remain outstanding.
- User already authorized confirmation and the fix; implementation follows this recorded plan without another permission round.
