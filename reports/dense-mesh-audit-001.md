# Independent dense-mesh screen audit

Checks: 869 passed, 0 failed. Attempts: 24; accepted: 24; failed: 0.

| Condition | N | R | CL | CD | State |
|---|---:|---:|---:|---:|---|
| NACA0008; Re1e+06; alpha10 | 160 | 0.2 | 1.0229 | 0.02591 | success |
| NACA0008; Re1e+06; alpha10 | 160 | 1.0 | 1.0456 | 0.02075 | success |
| NACA0008; Re1e+06; alpha10 | 200 | 0.2 | 1.0193 | 0.02639 | success |
| NACA0008; Re1e+06; alpha10 | 200 | 1.0 | 1.0469 | 0.02043 | success |
| NACA0008; Re1e+06; alpha10 | 240 | 0.2 | 1.0385 | 0.02237 | success |
| NACA0008; Re1e+06; alpha10 | 240 | 1.0 | 1.0479 | 0.02011 | success |
| NACA0012; Re500000; alpha-4 | 160 | 0.2 | -0.4791 | 0.009 | success |
| NACA0012; Re500000; alpha-4 | 160 | 1.0 | -0.4807 | 0.00899 | success |
| NACA0012; Re500000; alpha-4 | 200 | 0.2 | -0.479 | 0.00901 | success |
| NACA0012; Re500000; alpha-4 | 200 | 1.0 | -0.4793 | 0.00899 | success |
| NACA0012; Re500000; alpha-4 | 240 | 0.2 | -0.4794 | 0.00901 | success |
| NACA0012; Re500000; alpha-4 | 240 | 1.0 | -0.4786 | 0.00901 | success |
| NACA0012; Re500000; alpha4 | 160 | 0.2 | 0.4792 | 0.009 | success |
| NACA0012; Re500000; alpha4 | 160 | 1.0 | 0.4807 | 0.00899 | success |
| NACA0012; Re500000; alpha4 | 200 | 0.2 | 0.479 | 0.00901 | success |
| NACA0012; Re500000; alpha4 | 200 | 1.0 | 0.4793 | 0.00899 | success |
| NACA0012; Re500000; alpha4 | 240 | 0.2 | 0.4794 | 0.00901 | success |
| NACA0012; Re500000; alpha4 | 240 | 1.0 | 0.4786 | 0.009 | success |
| NACA2412; Re1e+06; alpha4 | 160 | 0.2 | 0.7168 | 0.00701 | success |
| NACA2412; Re1e+06; alpha4 | 160 | 1.0 | 0.717 | 0.00699 | success |
| NACA2412; Re1e+06; alpha4 | 200 | 0.2 | 0.7168 | 0.00702 | success |
| NACA2412; Re1e+06; alpha4 | 200 | 1.0 | 0.7168 | 0.00701 | success |
| NACA2412; Re1e+06; alpha4 | 240 | 0.2 | 0.717 | 0.00702 | success |
| NACA2412; Re1e+06; alpha4 | 240 | 1.0 | 0.7168 | 0.00701 | success |

## NACA0008 local spacing and accepted-solution diagnostics

| N | R | State | Window nodes upper/lower | Upper x=.01 bracket spacing | Top transition | Upper max posttransition Hk drop |
|---|---|---|---|---|---|---|
| 160 | 0.2 | success | 4/4 | 0.005280000000000062 | 0.008 | 5.875 |
| 160 | 1.0 | success | 10/10 | 0.0017900000000000693 | 0.008 | 7.25 |
| 200 | 0.2 | success | 4/4 | 0.004269999999999996 | 0.0081 | 1.4319999999999995 |
| 200 | 1.0 | success | 12/12 | 0.0014300000000000423 | 0.0084 | 2.0450000000000004 |
| 240 | 0.2 | success | 4/4 | 0.003669999999999951 | 0.0082 | 3.0220000000000002 |
| 240 | 1.0 | success | 14/14 | 0.0011899999999999133 | 0.0085 | 2.13 |

- A saved converged row is not a verified accurate label.
- Export algebra checks serialization consistency only.
- Mesh/DUMP x and s round to 5dp; arclength differences have at most 0.00001 serialization error.
- Posttransition Hk diagnostics only apply here to symmetric NACA0008 with coincident chord axes.
- Transition x rounds to 4dp and Hk to 3dp; Hk differences have at most .001 serialization error.
- No acceptance tolerance or numerical error bound is inferred from this selected screen.
- Unconverged boundary-layer values are diagnostic outputs, never aerodynamic solutions.


## Separate R=4 followup

Checks: 485 passed, 0 failed. Attempts: 13; accepted: 13; failed: 0.

| Condition | N | Iterations | Coordinate points/side | CL | CD |
|---|---:|---:|---:|---:|---:|
| NACA0008; Re1e+06; alpha10 | 200 | 200 | 81 | 1.05 | 0.01968 |
| NACA0008; Re1e+06; alpha10 | 240 | 200 | 81 | 1.0512 | 0.01958 |
| NACA0012; Re500000; alpha-4 | 200 | 200 | 81 | -0.4808 | 0.00899 |
| NACA0012; Re500000; alpha-4 | 240 | 200 | 81 | -0.4798 | 0.009 |
| NACA0012; Re500000; alpha4 | 200 | 200 | 81 | 0.4809 | 0.00899 |
| NACA0012; Re500000; alpha4 | 240 | 200 | 81 | 0.4799 | 0.009 |
| NACA2412; Re1e+06; alpha4 | 200 | 200 | 81 | 0.7166 | 0.007 |
| NACA2412; Re1e+06; alpha4 | 240 | 200 | 81 | 0.7164 | 0.00701 |
| NACA0008; Re1e+06; alpha10 | 240 | 400 | 81 | 1.0512 | 0.01958 |
| NACA0012; Re500000; alpha-4 | 240 | 400 | 81 | -0.4798 | 0.009 |
| NACA0012; Re500000; alpha4 | 240 | 400 | 81 | 0.4799 | 0.009 |
| NACA2412; Re1e+06; alpha4 | 240 | 400 | 81 | 0.7164 | 0.00701 |
| NACA0008; Re1e+06; alpha10 | 240 | 200 | 161 | 1.0508 | 0.01958 |

### NACA0008 followup local spacing

| N | Iterations | Coordinate points/side | Window nodes upper/lower | Upper x=.01 bracket spacing | Top transition | Upper max posttransition Hk drop |
|---|---|---|---|---|---|---|
| 200 | 200 | 81 | 13/13 | 0.0013799999999999368 | 0.0073 | 4.966999999999999 |
| 240 | 200 | 81 | 15/15 | 0.0011299999999999644 | 0.0076 | 3.045 |
| 240 | 400 | 81 | 15/15 | 0.0011299999999999644 | 0.0076 | 3.045 |
| 240 | 200 | 161 | 15/15 | 0.0011400000000000299 | 0.0076 | 3.045 |

Numerical accuracy remains unresolved: these selected numerical diagnostics cannot establish an error interval or verify the entire supported range. No training release.
