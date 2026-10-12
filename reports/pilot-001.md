# Reference-data pilot 001

Recorded 2026-10-12. Project: **AI-Based Real-Time Aerodynamic Prediction and Optimization of Airfoils Using Surrogate Modeling**.

## Outcome

The first pipeline generated geometry, executed the official XFOIL 6.99 Windows binary in fresh per-case directories, validated saved-polar metadata, and exported accepted labels. All **30/30** configured pilot cases were accepted; no real failures occurred in this small sample. Failure handling was separately verified with simulated missing output, timeout, process errors, malformed polar rows and mismatched settings.

Seventeen automated tests pass. An independent review identified missing polar-header validation; the runner now rejects metadata that disagree with requested geometry, operating mode, Reynolds number, Mach, Ncrit or transition limits. Six wrong-metadata subcases verify this correction.

| Batch | Attempts | Accepted | Settings changed from baseline |
| --- | ---: | ---: | --- |
| `pilot-001` | 30 | 30 | None |
| `pilot-repeat` | 6 | 6 | None; independent repeat |
| `pilot-panels-240` | 6 | 6 | Panels 160 → 240 |
| `pilot-iterations-400` | 6 | 6 | Iteration limit 200 → 400 |

Baseline: NACA 0012, 2412 and 4415; Re 500,000 and 1,000,000; alpha −4°, 0°, 4°, 8°, 10°; Mach 0; Ncrit 9; transition limits 1.0/1.0; finite trailing edge; 81 coordinate points per side; 160 solver panels; 200 iterations; 30-second timeout. Checks used the same three airfoils at Re 1,000,000 and alpha 4°/10°.

| Check versus baseline | Maximum absolute ΔCL | Maximum absolute ΔCD |
| --- | ---: | ---: |
| Repeat, six cases | 0.0000 | 0.00000 |
| 240 panels, six cases | 0.0014 | 0.00009 |
| 400 iterations, six cases | 0.0000 | 0.00000 |

These differences are at the precision of XFOIL's saved polar output. The largest panel difference occurred for NACA 2412, Re 1,000,000, alpha 10°. Across the baseline, CL ranged from −0.4798 to 1.4341 and CD from 0.00540 to 0.01956. The baseline median case time was **0.083 seconds**, measured from process launch through polar parsing, excluding geometry and file preparation. It is a local pilot observation, not surrogate latency or a formal speed benchmark.

## Evidence and reproduction

Raw evidence is local under `E:\my projects\capstone\data\raw\`. Each batch has a manifest with complete settings, executable/source hashes and environment, all attempted rows, accepted rows, and per-case logs/input/polar/result files. [pilot-001.json](pilot-001.json) records individual sensitivity differences and SHA-256 hashes of each accepted-label export. Download provenance is in [../tools/SOURCES.md](../tools/SOURCES.md).

```powershell
Set-Location 'E:\my projects\capstone'
C:\Python313\python.exe -m unittest discover -s tests -v
C:\Python313\python.exe -m capstone pilot --output data/raw/pilot-002
```

To reproduce a check batch, make a new six-key configuration matching the `config` object in that batch's `manifest.json`, then pass it with `--config` and a new `--output` directory. No results are overwritten. Python 3.13.2 was used; this slice has no third-party Python dependencies.

## Interpretation and next gate

This establishes a working, auditable reference-data pipeline and limited numerical repeatability. It does not establish agreement with wind-tunnel experiments or higher-fidelity CFD, validate the full proposed geometry/Reynolds envelope, prove panel independence, or evaluate any surrogate model. Only three geometry groups exist; they are insufficient for a defensible held-out surrogate comparison.

Before bulk labels or training: probe the wider domain and its difficult boundary cases, choose the reference settings using a broader sensitivity check, freeze label-acceptance and sampling rules, then generate enough distinct geometry groups for disjoint train/validation/test sets. Preserve every failed case in that larger sweep and report the actual failure rate.
