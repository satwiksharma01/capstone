# Initialization sensitivity diagnostic 001

Recorded 2026-10-13. Reproduce the fixed diagnostic with `python -m capstone diagnose --output data/raw/initialization-new` in a fresh directory. Evidence: `data/raw/initialization-001`, [machine-readable summary](initialization-001.json), and [previous verification](verification-001.md).

## Question and fixed protocol

Can gradual angle initialization recover failed target points or reduce the observed panel sensitivity without changing physical settings? The [official XFOIL manual](https://web.mit.edu/drela/Public/web/xfoil/xfoil_doc.txt) recommends gradual angle changes to improve the Newton starting guess. It does not guarantee convergence, prescribe our step size, or establish physical accuracy.

Thirteen conditions were selected before running: all nine 240-panel failures from verification-001, the largest CL and CD panel differences, and two normal controls. Each runs cold and with continuation at 160 and 240 panels: 52 fresh target processes. Continuation starts at zero and approaches the target with steps no greater than one degree. This experiment scheduled 112 extra seed ALFA commands, for 164 total point commands. Four zero-angle continuation targets have no seeds and intentionally repeat the cold calculation.

Geometry bytes, nominal-chord conventions, Reynolds, Mach 0, Ncrit 9, transition limits 1/1, 81 coordinate points per side and 200 iterations match between methods. Both methods use the same 15-second process timeout. Existing verification data remains intact. The plan and exact source hashes were saved before execution. The exact experiment source is preserved in `source_snapshot/` and verified against its manifest hashes.

## Results

| Batch | Accepted targets / attempted | Complete nonempty seed paths |
|---|---:|---:|
| Cold, 160 panels | 10/13 | 0 |
| Continuation, 160 panels | 8/13 | 8 |
| Cold, 240 panels | 4/13 | 0 |
| Continuation, 240 panels | 5/13 | 7 |

Overall: 27 target successes, 25 target nonconvergences; no timeouts, process errors or parse errors. Of 112 requested seed points, 95 have valid saved rows. A complete seed path does not imply that the target converged: the target is accepted separately.

- At 240 panels, NACA0012, Re500000, alpha +4 degrees recovered with every seed converged. Its target CL is 0.4794 and CD is 0.00901.
- At 160 panels, continuation lost the cold successes for NACA6208 at alpha -4 degrees, Re500000 and Re2000000. Their seed paths were incomplete. Recovery therefore cannot be generalized across this domain.
- Jointly accepted cold/continuation targets are identical at saved precision. All 26 fresh cold targets reproduce the earlier verification states and accepted CL/CD values exactly at saved precision.
- Maximum 160-to-240-panel differences remain 0.0201 in CL and 0.00147 in CD under both methods. The diagnostic does not resolve panel sensitivity.

These are selected difficult cases, not a representative success-rate estimate. Repeated settings and seed points are not independent training examples. Differences and equality at printed precision do not constitute uncertainty bounds.

## Label and precision safeguards

Each process saves seed and target points together in `polar.txt`; only the unique requested target row can enter `labels.csv`. Requested and valid saved seed angles are recorded separately. `initialization_complete` is true only when every nonempty requested seed path has valid saved rows; false means missing seed evidence, and null means no seed path or coverage could not be evaluated. Continuation may proceed after a failed seed, so the method name alone never proves a converged history.

The experiment used protocol 3. Before finalizing the implementation, an additional regression exposed seed/target aliasing for fractional targets near an integer: both could round to the same saved alpha. Protocol 4 uses equally spaced steps no larger than one degree and skips seeding when the entire span is at most 0.00102 degrees (twice the parser's rounding allowance). Its integer-angle diagnostic command paths are unchanged. Strict saved-polar acceptance remains in force. Exact original source and manifests are retained; later protocol identifiers are intentionally different.

## Error ledger and next gate

| Component | Evidence / state |
|---|---|
| Initialization | Measured recovery and loss; not a universal remedy |
| Panel discretization | Worst differences persist; unresolved |
| Seed history | 95/112 saved valid points; incomplete paths explicitly retained |
| Saved precision | Alpha step 0.001 degrees, CL 0.0001, CD 0.00001; equality can hide smaller differences |
| Geometry and other numerical checks | See verification-001; conventions and independent point checks retained |
| Physical model and experimental agreement | Unresolved; no matched experimental benchmark added |
| Surrogate / optimization error | Unmeasured; no training or optimization claim |

G1 remains partial. Continuation stays an explicit diagnostic option; the production pilot continues to default to cold initialization. Next investigate local boundary-layer/panel resolution for affected cases and obtain matched experimental reference data, then justify settings, operating scope and acceptance criteria before bulk labels or training. Do not discard these failures or loosen tolerances to produce a passing dataset.

Final runtime check: three real XFOIL cases at alpha 1.0001, -1.0001 and 0.0001 degrees were accepted after the rounding correction. Evidence is preserved in data/raw/rounding-check-001. All 27 automated tests pass. These checks verify parsing and path behavior, not experimental accuracy.
