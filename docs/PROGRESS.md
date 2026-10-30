# Capstone teammate handoff

Prepared 30 October 2026 from the active repository and the project's latest status/evidence, dated 27 October 2026. This is a portable handoff; the original working status note remains `D:\obsidian\capstone\4 progress\capstone status.md`.

## What is complete

| Area | Evidence-backed outcome |
|---|---|
| Geometry and solver pipeline | NACA four-digit geometry, canonical identities, isolated XFOIL calls, saved-polar validation, explicit failed cases, and versioned exports are implemented. |
| Initial pilot | 30/30 configured cases accepted; this demonstrates the pipeline for that sample. See [pilot report](../reports/pilot-001.md). |
| Wider verification | 456/477 attempts accepted; failures and panel sensitivity remain documented. See [verification report](../reports/verification-001.md). |
| Solver/build diagnostics | Reproducible source builds, surface/wake controls, precise diagnostic exports, and a verified headless plotting setup correction. See [build report](../reports/solver-build-001.md), [diagnostic report](../reports/diagnostic-study-001.md), and [setup correction](../reports/setup-fix-001.md). |
| Software validation | 116 repository tests passed on 30 October 2026 using `python -m unittest discover -s tests`. No production solver campaign was rerun for this documentation handoff. |
| Recent local numerical investigation | Controlled insertion, pressure reconstruction, fixed rear-density refinement, lower-profile reconstruction, and crossed surface/wake controls have narrowed the remaining drag-sensitivity question. Detailed recent archives are still local. |

## Latest numerical findings

The following observations come from selected diagnostic cases, not full-domain validation or a released training dataset:

- The fixed rear-density family has four eligible calibration procedures. The lift fit passes all 16 frozen order-sensitivity corners; the drag fit passes only 2/16. The combined fit is rejected. The fresh finest-resolution flow remains unrun, so the lift prediction is also unvalidated.
- The current middle-interval surface/wake comparison shows surface-setting changes dominate the measured drag difference. Wake-only changes are below the frozen detection threshold in that comparison; that does not prove wake convergence.
- At fixed requested wake count 408, the drag changes across surface levels 1020 -> 1141 -> 1275 -> 1429 are approximately -0.0000171022, -0.0000075913, and -0.0000171734. The uneven pattern persists. No new confirmed solver defect or justified drag-error bound was established.

Source reports on the original machine: `reports/candidate-rear-family-001.md`, `reports/current-surface-wake-cross-001.md`, and `reports/fixed-wake-surface-control-001.md`. These were uncommitted at handoff and are not implied to be present in a fresh clone. Raw records and independent audits remain under the local `data/raw/` and `.work/` trees. Request those archives before attempting to reproduce or extend the latest diagnostic studies.

## What remains

| Milestone | State / next gate |
|---|---|
| Numerical verification | In progress. Drag extrapolation, difficult cases including Re1M conditions, full supported-domain coverage, and justified total per-case numerical uncertainty remain unresolved. |
| Bulk dataset and split | Not started. Requires passing the reference-data gate and geometry-disjoint splits. Historical accepted pilot rows are not a blanket training release. |
| Surrogate comparison | Not started. No trained model, held-out accuracy, or measured inference latency. |
| Interactive prediction tool | Not started. |
| Optimization | Not started. No demonstrated drag improvement. |
| Physical validation | Not established. Numerical checks do not replace experimental agreement. |
| Paper | Preparation/submission status is not established by the inspected repository. The review notice requires the draft to be completed and submitted before December 2026. |

## Next work in order

1. Inspect existing native surface-gradient, moving-transition, and pressure-integration evidence to choose one justified surface-spacing intervention.
2. Freeze a node-preserving insertion control and its gates before any new flow. Preserve rejected fits and withheld finest-flow cases.
3. Establish defensible numerical-error accounting and supported-domain verification before releasing training labels.
4. Generate the bulk dataset, hold out complete geometry groups, train baselines, then evaluate prediction, application latency, and optimization with fresh reference checks.

For collaboration now, one teammate can own the numerical evidence/gate while the other audits references, organizes the review narrative, and prepares the paper structure. Model training must wait for the numerical gate.

## Review context

The review is scheduled for **2-3 November 2026**, with **15 minutes** to cover the research gap, solution, completed work/results, pending work, and paper preparation. Cite each supporting method/result directly. Do not present planned AI functionality as completed work or accepted XFOIL rows as proof of physical accuracy.
