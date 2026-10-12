# Numerical verification 001

Recorded 2026-10-12. Reproduce with `python -m capstone study --output data/raw/verification-new` using a new directory. Raw evidence is retained in `data/raw/verification-001`; compact evidence and artifact hashes are in [verification-001.json](verification-001.json).

## Independent mathematical checks

Six published NACA 2412/4415 surface-coordinate rows and twenty independent 70-digit Decimal worked stations pass. See [fixture provenance](../tests/fixtures/README.md). Published-coordinate tolerance is 5.1e-7 nominal chord; independent-arithmetic tolerance is 2e-14. These are implementation checks at selected points, not aerodynamic validation. No geometry equation was changed.

The generator uses finite trailing-edge thickness, applied normal to the mean line. Coordinates, Reynolds number and coefficients use the nominal generating chord, set to one; alpha is in degrees relative to the generating x axis. Coordinates are not subsequently normalized. XFOIL's fitted spline leading edge and geometric chord can differ: NACA 6618 logs report LE (-0.00067, 0.00699), chord 1.00069. This is a reference convention, not a claim of exact fitted-unit-chord geometry. External comparisons must reconcile chord, angle, force and moment conventions first. XFOIL's coefficient and Reynolds definitions are documented in the [official manual](https://web.mit.edu/drela/Public/web/xfoil/xfoil_doc.txt).

## Study and observed results

Nine geometries (0012, 2412, 4415, 0008, 0018, 2208, 2618, 6208, 6618), Reynolds 0.5/1/2 million, and alpha -4/0/4/8/10 degrees: 135 cases at each of 80, 160 and 240 panel nodes. Two 36-case corner batches check 161 versus 81 coordinate points per side and 400 versus 200 iterations at 240 panels. Panel-node changes were confirmed in solver logs. All settings and failures remain available.

477 attempts: 456 accepted saved polar rows, 21 nonconverged attempts. These counts include repeated conditions under different settings, not 456 independent training examples. Batch accepted counts: 132/135 at 80 panels, 132/135 at 160, 126/135 at 240, 33/36 for each corner batch.

| Comparison | Both accepted / paired | Max absolute delta CL | Max absolute delta CD |
|---|---:|---:|---:|
| panels-80-to-160 | 130/135 | 0.06070 | 0.01002 |
| panels-160-to-240 | 126/135 | 0.02010 | 0.00147 |
| coordinates-81-to-161 | 31/36 | 0.00210 | 0.00033 |
| iterations-200-to-400 | 32/36 | 0.00000 | 0.00000 |

Differences use variant minus baseline and exclude a coefficient comparison whenever either attempt failed. More panel nodes did not consistently ensure convergence. Equal iteration-check values mean equal saved output only. No numerical error bound or accepted reference setting is established by these differences. Per-comparison worst-case identities are retained in the JSON report.

## Error ledger and next gate

| Component | Evidence | State / consequence |
|---|---|---|
| Geometry mathematics | Published rows and independent arithmetic checks | Verified at selected stations; fitted-chord convention explicitly declared |
| Coordinate serialization | Ten decimal places, nominal half-step 5e-11 chord | Input rounding quantified; propagated coefficient effect unresolved |
| Coordinate sampling | 81 to 161 points/side corner comparison | Measured sensitivity; not a certified bound |
| Panel discretization | 80/160/240 study and failures above | Unresolved; investigate affected cases before bulk labels |
| Iteration limit | 32 jointly accepted corner pairs identical | Saved precision only; failed pairs retained |
| Polar rounding | CL step 0.0001; CD step 0.00001 | Nominal half-step 0.00005 and 0.000005 respectively; two rounded outputs can hide a difference up to one step |
| Physical model / transition | XFOIL, Mach 0, Ncrit 9, transition limits 1/1 | Unresolved; transition sensitivity is model uncertainty |
| Experimental agreement | No matched experimental benchmark yet | Unresolved; convergence does not prove physical accuracy |
| Surrogate and optimizer | Not implemented | Unmeasured; no accuracy or optimization gain claim |

Windows newline translation previously made raw geometry file byte hashes differ from the canonical LF geometry identity. Protocol 2 now writes LF explicitly; regression assertions verify raw file hashes. Historical pilot files are preserved: their identity represented canonical text, not raw CRLF bytes. The coordinate numbers and earlier aerodynamic results are not changed by this correction.

G1 remains partial. Next: inspect failure locations and panel sensitivity, reconcile experimental reference conventions, then freeze justified operating bounds and application-specific acceptance tolerances before dataset generation or training. A global average error or this study's maximum difference cannot serve as a local certified uncertainty bound.
