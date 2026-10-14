# Independent high-resolution evidence audit

Reviewed 2026-10-15. Reads preserved files using only Python's standard library; does not import capstone or execute XFOIL.

Checks: 1929 passed; 0 failed. Training remains blocked.

## Capacity

Actual binary supports requested surface N through 494 and clamps N=500 to 494. Inviscid probes do not exercise wake/BL capacity.

Requested 240/280/320/400/494 nodes are exported exactly. Request 500 is reduced to 494 with an explicit array warning. Menu entries containing 'x/c limits' are informational.

## Study

Targets 20; accepted 15; states {'success': 15, 'nonconverged': 3, 'timeout': 2}. Readable matched exports: 17, 5568 surface nodes, zero Cp/Ue rounding-envelope violations.

| Condition | N | Iterations | Points/side | Kind | State | CL | CD |
|---|---:|---:|---:|---|---|---:|---:|
| NACA0008, Re=1e+06, alpha=10 | 240 | 200 | 81 | base | success | 1.0479 | 0.02011 |
| NACA0008, Re=1e+06, alpha=10 | 272 | 200 | 81 | base | success | 1.0469 | 0.0204 |
| NACA0008, Re=1e+06, alpha=10 | 320 | 200 | 81 | base | success | 1.0487 | 0.02 |
| NACA0008, Re=1e+06, alpha=10 | 400 | 200 | 81 | base | success | 1.0486 | 0.02004 |
| NACA0008, Re=1e+06, alpha=10 | 480 | 200 | 81 | base | success | 1.0485 | 0.02005 |
| NACA6208, Re=500000, alpha=-4 | 240 | 200 | 81 | base | success | 0.145 | 0.04155 |
| NACA6208, Re=500000, alpha=-4 | 272 | 200 | 81 | base | nonconverged | None | None |
| NACA6208, Re=500000, alpha=-4 | 320 | 200 | 81 | base | success | 0.1437 | 0.0416 |
| NACA6208, Re=500000, alpha=-4 | 400 | 200 | 81 | base | success | 0.1441 | 0.04156 |
| NACA6208, Re=500000, alpha=-4 | 480 | 200 | 81 | base | timeout | None | None |
| NACA6208, Re=1e+06, alpha=-4 | 240 | 200 | 81 | base | nonconverged | None | None |
| NACA6208, Re=1e+06, alpha=-4 | 272 | 200 | 81 | base | success | 0.1399 | 0.04032 |
| NACA6208, Re=1e+06, alpha=-4 | 320 | 200 | 81 | base | nonconverged | None | None |
| NACA6208, Re=1e+06, alpha=-4 | 400 | 200 | 81 | base | success | 0.1388 | 0.0406 |
| NACA6208, Re=1e+06, alpha=-4 | 480 | 200 | 81 | base | timeout | None | None |
| NACA2412, Re=1e+06, alpha=4 | 240 | 200 | 81 | base | success | 0.7168 | 0.00701 |
| NACA2412, Re=1e+06, alpha=4 | 272 | 200 | 81 | base | success | 0.7169 | 0.00702 |
| NACA2412, Re=1e+06, alpha=4 | 320 | 200 | 81 | base | success | 0.7168 | 0.00703 |
| NACA2412, Re=1e+06, alpha=4 | 400 | 200 | 81 | base | success | 0.7171 | 0.00702 |
| NACA2412, Re=1e+06, alpha=4 | 480 | 200 | 81 | base | success | 0.7172 | 0.00703 |

All accepted exports match requested surface counts. Wake counts are 32 at N240 and 36 at N272/320/400/480. Cap warnings occur from N320 in this matrix; no panel-generation failure, surface clamp or BL overflow warning appears.

### NACA0008 upper-side local diagnostics

| N | Window nodes | x=.01 arclength bracket | Top transition | Largest fully posttransition Hk drop | Largest fully posttransition Ue step |
|---:|---:|---:|---:|---:|---:|
| 240 | 14 | 0.00119 | 0.0085 | 2.130 | 0.16605 |
| 272 | 16 | 0.00105 | 0.0086 | 5.183 | 0.16633 |
| 320 | 19 | 0.00088 | 0.0086 | 2.493 | 0.13866 |
| 400 | 24 | 0.00071 | 0.0087 | 2.718 | 0.11570 |
| 480 | 29 | 0.00059 | 0.0088 | 2.751 | 0.10031 |

## Followup

Targets 10; accepted 8; states {'success': 8, 'nonconverged': 1, 'timeout': 1}. Readable matched exports: 9, 4000 surface nodes, zero Cp/Ue rounding-envelope violations.

| Condition | N | Iterations | Points/side | Kind | State | CL | CD |
|---|---:|---:|---:|---|---|---:|---:|
| NACA0008, Re=1e+06, alpha=10 | 480 | 400 | 81 | iterations | success | 1.0485 | 0.02005 |
| NACA0008, Re=1e+06, alpha=10 | 480 | 200 | 161 | coordinates | success | 1.0481 | 0.02008 |
| NACA2412, Re=1e+06, alpha=4 | 480 | 400 | 81 | iterations | success | 0.7172 | 0.00703 |
| NACA2412, Re=1e+06, alpha=4 | 480 | 200 | 161 | coordinates | success | 0.7171 | 0.00703 |
| NACA6208, Re=500000, alpha=-4 | 400 | 400 | 81 | iterations | success | 0.1441 | 0.04156 |
| NACA6208, Re=500000, alpha=-4 | 400 | 200 | 161 | coordinates | success | 0.1444 | 0.0415 |
| NACA6208, Re=1e+06, alpha=-4 | 400 | 400 | 81 | iterations | success | 0.1388 | 0.0406 |
| NACA6208, Re=1e+06, alpha=-4 | 400 | 200 | 161 | coordinates | nonconverged | None | None |
| NACA6208, Re=500000, alpha=-4 | 480 | 200 | 81 | initialization | success | 0.1436 | 0.0416 |
| NACA6208, Re=1e+06, alpha=-4 | 480 | 200 | 81 | initialization | timeout | None | None |

All accepted exports match requested surface counts. Wake counts are 32 at N240 and 36 at N272/320/400/480. Cap warnings occur from N320 in this matrix; no panel-generation failure, surface clamp or BL overflow warning appears.

Four iteration checks reproduce saved base coefficients. Coordinate changes remain measured sensitivities rather than bounds. Every followup uses 30 seconds versus base 15 seconds, so comparisons also change timeout.
- NACA6208 Re=500000: requested seeds [0.0, -1.0, -2.0, -3.0], independently saved seeds [0.0, -1.0, -2.0, -3.0], target success, result completeness True.
- NACA6208 Re=1e+06: requested seeds [0.0, -1.0, -2.0, -3.0], independently saved seeds [0.0, -1.0], target timeout, result completeness None.

A timeout's unevaluated result seed status must not be interpreted as absence of saved seeds. The Re1M timeout preserves saved seeds 0 and -1. The recovered Re0.5M target does not identify whether initialization, longer timeout, or both caused recovery.

## Limitations

- Selected cases do not verify the full domain or establish error bounds.
- Iterations, input sampling, and a trusted matched reference still require separate verification.
- N=240/272 use 32/36 wake nodes; N>=280 caps at 36, so the first refinement is not a pure surface-only comparison.
- Fixed wake count does not freeze wake coordinates; those follow the solved flow and trailing-edge spacing.
- Local statistics apply only to symmetric 0008; 6208 fitted/nominal chord axes differ.
- Cp/Ue algebra tests serialization consistency, not aerodynamic accuracy.
- Dump x/s round to 5dp, transition to 4dp, Hk to 3dp; reported deltas are rounded diagnostics.
- Failed-solution exports are preserved diagnostics and cannot establish physical flow properties.

The N320 failed Re1M/6208 dump contains concatenated numeric fields and remains an unreadable failed-solution diagnostic. Timeout exports are absent. Neither condition is converted to a usable target.

The 0008 finest-mesh Hk and Ue increments remain above XFOIL's heuristic guidance. The small coefficient change cannot clear the gate. No constant-r GCI is computed from unequal refinement ratios or rounding-scale differences.
