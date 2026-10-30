# Capstone: airfoil prediction and optimization

**AI-Based Real-Time Aerodynamic Prediction and Optimization of Airfoils Using Surrogate Modeling**

The goal is to predict two-dimensional airfoil lift and drag quickly with a surrogate model, compare airfoil shapes, and optimize a candidate under stated constraints.

**Current stage (30 October 2026): reference-data generation and numerical verification.** The Python/XFOIL pipeline works. A trained surrogate, interactive application, and optimizer have not been implemented or evaluated. Numerical accuracy remains unresolved, so bulk training-label generation and model training are blocked.

## Start here

- [Current progress and next steps](docs/PROGRESS.md): teammate handoff, including the latest local investigation.
- [Pilot results](reports/pilot-001.md) and [wider verification](reports/verification-001.md): measured pipeline outcomes.
- [Numerical accuracy proposal](reports/numerical-accuracy-proposal.md): proposed budgets and unresolved error components.
- [Solver provenance and references](tools/SOURCES.md): official downloads, hashes, build tools, and scientific sources.
- [Development rules](AGENTS.md): accuracy requirements and evidence preservation.

Older reports and [HANDOFF.md](HANDOFF.md) are dated checkpoints. Use the current progress summary for the latest handoff. Detailed current research scripts, raw outputs, and some uncommitted reports remain on the original machine; this repository does not contain a complete reproducibility archive of every local diagnostic study.

## Requirements

- Python **3.11 or newer**; development and tests verified with Python 3.13.2 on Windows.
- The Python package uses the standard library and has no runtime dependencies.
- Solver runs additionally require the official Windows **XFOIL 6.99** executable. It is excluded from Git. Other platforms have not been verified.

## Quick start

Clone this repository using its GitHub **Code** menu, then open a terminal in the repository root.

```powershell
python --version
python -m unittest discover -s tests -v
python -m capstone --help
python -m capstone geometry 2412
```

Tests and geometry generation do not require downloading XFOIL. The latest local check on 30 October 2026 passed **116 tests**. These are software checks, not proof of aerodynamic accuracy.

For solver runs, download the Windows archive linked in [tools/SOURCES.md](tools/SOURCES.md), check its recorded hash, and extract `xfoil.exe` to `tools/xfoil/xfoil.exe`. The archive contains third-party software; retain its license and source notices.

```powershell
python -m capstone pilot --output data/raw/pilot-teammate-001
# Or use an executable stored elsewhere:
python -m capstone pilot --xfoil "C:\path\to\xfoil.exe" --output data/raw/pilot-teammate-002
```

Always use a **new output directory**. Existing runs are preserved rather than overwritten. No API key, cloud account, or machine-learning dependency is needed for this slice.

## Implemented workflow

1. Generate finite-trailing-edge NACA four-digit coordinates with canonical geometry identities.
2. Run XFOIL in isolated per-case directories and retain input settings, solver logs, and failures.
3. Validate saved-polar metadata and accept only a unique finite target row with positive viscous drag.
4. Export accepted rows separately from all attempts; failed coefficients remain blank.
5. Investigate geometry, initialization, iteration, surface mesh, wake, and exported flow sensitivity.

The baseline [pilot configuration](configs/pilot.json) contains 30 cases: NACA 0012, 2412, and 4415; Reynolds numbers 500,000 and 1,000,000; angles -4, 0, 4, 8, and 10 degrees. It uses Mach 0, Ncrit 9, natural transition with forced-transition limits at the trailing edge, 160 solver panels, and 200 iterations.

The currently enforced input envelope is camber 0-6%, camber position 20-60% for cambered sections, thickness 8-18%, Reynolds 500,000-2,000,000, and alpha -4 to 10 degrees. This is an input restriction, **not a validated accuracy envelope**. Entire geometry groups must be separated in later training and evaluation splits.

## Commands

| Command | Purpose |
|---|---|
| `python -m capstone geometry 2412` | Print the airfoil coordinate file |
| `python -m capstone pilot --output data/raw/pilot-new` | Run the 30-case pilot |
| `python -m capstone study --output data/raw/verification-new` | Run the fixed 477-attempt verification study |
| `python -m capstone diagnose --output data/raw/initialization-new` | Compare cold and angle-continuation initialization |
| `python -m capstone panel-study --output data/raw/panel-new` | Compare selected front-region panel distributions |

Diagnostic studies can take much longer than the pilot. Research tools under `tools/` may require a separately built solver, pinned local compiler/source artifacts, and matching frozen manifests. Read the relevant report before running them; do not substitute the official executable for a research build or rerun withheld cases casually.

## Repository map

| Path | Contents |
|---|---|
| `capstone/` | Geometry, solver wrapper, acceptance checks, study drivers, and command-line interface |
| `configs/` | Pilot and verification configurations |
| `tests/` | Software tests and independent geometry fixtures |
| `tools/` | Build/patch tooling and diagnostic study drivers |
| `reports/` | Dated reports, summaries, and figures available in Git |
| `docs/PROGRESS.md` | Current portable teammate handoff |
| `tasks/` | Development plans; some historical plans are superseded |

Local outputs under `data/raw/` include `manifest.json`, geometry files, per-case logs/settings/polars/results, `attempts.csv`, `labels.csv`, and `summary.json`. Downloaded solvers, compilers, raw data, processed data, and generated Graphify maps are excluded from Git. Uncommitted `.work/` research artifacts are not part of the shared snapshot.

## Accuracy and collaboration

Solver convergence alone does not establish numerical accuracy or physical validity. Keep geometry/input error, numerical error, saved-output rounding, surrogate generalization, and physical-model/experimental uncertainty separate. Unknown error is never zero. Proposed budgets of **0.005 CL** and **0.00010 CD** are not demonstrated error bounds.

Before training: establish stable refinement/iteration behavior over the supported domain, justify per-case numerical uncertainty, and freeze acceptance criteria. Before claiming optimization gains: check candidate and baseline with matching reference settings and defensible uncertainty intervals.

Use a small branch for each change, run the tests, retain failed cases, and include the evidence/report in the change description. Coordinate experiment ownership before launching long studies. Do not loosen gates to meet the presentation deadline.

## References and license

Scientific and software provenance is recorded in [tools/SOURCES.md](tools/SOURCES.md), report-specific references, and [test-fixture provenance](tests/fixtures/README.md). Cite the source that actually supports each method or result.

XFOIL is third-party software distributed under the GNU GPL; its original licensing terms apply. No license has yet been selected for this project's original code. Repository access alone does not grant an open-source license.
