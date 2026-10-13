# Independent panel-placement study audit

Recorded 2026-10-13; source evidence: `E:\my projects\capstone\data\raw\panel-placement-001`.

Checks: 3042 passed; 0 failed. Attempts: 78; saved converged: 59; nonconverged: 19.
Matched surface exports: 75/78; total surface nodes: 15040. Mach-0 Cp algebra violations beyond printed-rounding envelopes: 0.

## All conditions

Entries show CL / CD, or failure. Fixed settings and geometry hashes were checked independently.

| Case | Condition | Default160 | Default240 | Front005160 | Front005240 | Front015160 | Front015240 |
|---|---|---|---|---|---|---|---|
| 0001 | NACA0012; Re500000; alpha -4 | -0.4798 / 0.00900 | nonconverged | -0.4790 / 0.00900 | -0.4793 / 0.00901 | -0.4798 / 0.00900 | -0.4794 / 0.00901 |
| 0002 | NACA0012; Re500000; alpha 4 | 0.4799 / 0.00900 | nonconverged | 0.4790 / 0.00900 | 0.4793 / 0.00901 | 0.4798 / 0.00900 | 0.4794 / 0.00901 |
| 0003 | NACA4415; Re1000000; alpha -4 | 0.0412 / 0.00808 | nonconverged | 0.0413 / 0.00807 | 0.0414 / 0.00810 | 0.0419 / 0.00808 | 0.0414 / 0.00811 |
| 0004 | NACA0008; Re500000; alpha 10 | nonconverged | nonconverged | nonconverged | 0.9698 / 0.03693 | nonconverged | nonconverged |
| 0005 | NACA2618; Re1000000; alpha 0 | 0.2931 / 0.00705 | nonconverged | 0.2929 / 0.00703 | 0.2925 / 0.00706 | 0.2933 / 0.00701 | 0.2928 / 0.00706 |
| 0006 | NACA6208; Re500000; alpha -4 | 0.1485 / 0.04146 | nonconverged | 0.1460 / 0.01479 | 0.1480 / 0.04142 | 0.1422 / 0.04262 | 0.1407 / 0.04249 |
| 0007 | NACA6208; Re500000; alpha 0 | nonconverged | nonconverged | 0.5933 / 0.01383 | 0.5932 / 0.01408 | 0.5929 / 0.01424 | 0.5933 / 0.01390 |
| 0008 | NACA6208; Re1000000; alpha -4 | nonconverged | nonconverged | 0.1490 / 0.04067 | 0.1387 / 0.02839 | nonconverged | 0.1366 / 0.04124 |
| 0009 | NACA6208; Re2000000; alpha -4 | 0.1342 / 0.04065 | nonconverged | 0.1386 / 0.04099 | nonconverged | nonconverged | 0.1415 / 0.03045 |
| 0010 | NACA6618; Re500000; alpha -4 | 0.3649 / 0.01187 | 0.3850 / 0.01150 | 0.3699 / 0.01171 | 0.3809 / 0.01154 | 0.3701 / 0.01173 | 0.3831 / 0.01153 |
| 0011 | NACA0008; Re1000000; alpha 10 | 1.0325 / 0.02372 | 1.0382 / 0.02225 | nonconverged | 1.0348 / 0.02295 | 0.9914 / 0.03254 | 1.0249 / 0.02497 |
| 0012 | NACA0012; Re1000000; alpha 4 | 0.4276 / 0.00728 | 0.4280 / 0.00730 | 0.4284 / 0.00730 | 0.4274 / 0.00730 | 0.4269 / 0.00729 | 0.4279 / 0.00730 |
| 0013 | NACA2412; Re1000000; alpha 4 | 0.7168 / 0.00700 | 0.7169 / 0.00702 | 0.7176 / 0.00700 | 0.7174 / 0.00702 | 0.7181 / 0.00695 | 0.7175 / 0.00700 |

## NACA0008, Re1M, alpha10 surface resolution

Front counts are geometrical upper/lower surface nodes with nominal x in [0,.05]. This symmetric airfoil has coincident nominal and fitted chord axes. Post-transition intervals require both nodes beyond the printed transition coordinate plus its rounding envelope; this is a diagnostic, not a certification criterion.

| Batch | Accepted | Front nodes upper/lower | Upper transition | Upper max post-transition Hk drop | Upper Hk-drop x pair | Upper center-bracket x pair / arc length |
|---|---|---|---|---|---|---|
| default-160 | True | 12/12 | 0.0078 | 5.425000000000001 | [0.00904, 0.0127] | [0.00904, 0.0127] / 0.0041200000000000125 |
| default-240 | True | 18/18 | 0.0083 | 9.57 | [0.00845, 0.01066] | [0.00845, 0.01066] / 0.0025200000000000777 |
| front005-160 | False | 11/11 | None | None | None | [0.0051, 0.00961] / 0.005369999999999986 |
| front005-240 | True | 17/17 | 0.0073 | 9.874 | [0.00752, 0.01062] | [0.00752, 0.01062] / 0.003569999999999962 |
| front015-160 | True | 10/10 | 0.0087 | 4.005 | [0.01197, 0.01765] | [0.00662, 0.01197] / 0.006159999999999943 |
| front015-240 | True | 15/15 | 0.0059 | 12.944 | [0.00598, 0.00943] | [0.00943, 0.0131] / 0.0041200000000000125 |

## Limits

- Export consistency is not physical validation.
- Accepted means a saved solver-converged row, not numerical accuracy.
- Global gradient statistics are not post-transition pass tests.
- Post-transition checks here apply only to the symmetric NACA0008 with coincident nominal/fitted chord axes.
- 19 unconverged exports are not aerodynamic solutions.
- Printed-rounding envelopes are serialization bounds, not discretization or physical error bounds.

The detailed JSON includes per-condition recoveries/losses, every identity check, panel spacing, three earliest fully post-transition intervals, and all export residual summaries.

## Bounded followup

Checks: 916 passed, 0 failed; 24 attempts, 22 saved converged, two nonconverged. All six repeated 240-node outcomes/CL/CD exactly reproduce panel-placement-001 at saved precision.
Matched exports: 24/24; 5040 surface nodes; zero Mach-0 Cp algebra/printed-rounding violations.

| Condition | Profile | CL180 / CD180 | CL200 / CD200 | CL220 / CD220 | CL240 / CD240 |
|---|---|---|---|---|---|
| NACA6208; Re500000; alpha-4 | front005 | 0.1503 / 0.04177 | 0.1510 / 0.04161 | 0.1498 / 0.04147 | 0.1480 / 0.04142 |
| NACA6208; Re500000; alpha-4 | front015 | 0.1567 / 0.04194 | 0.1404 / 0.04249 | 0.1491 / 0.04193 | 0.1407 / 0.04249 |
| NACA6208; Re1000000; alpha-4 | front005 | 0.1354 / 0.04158 | 0.1399 / 0.02277 | nonconverged | 0.1387 / 0.02839 |
| NACA6208; Re1000000; alpha-4 | front015 | nonconverged | 0.1394 / 0.04138 | 0.1487 / 0.02803 | 0.1366 / 0.04124 |
| NACA2412; Re1000000; alpha4 | front005 | 0.7175 / 0.00700 | 0.7174 / 0.00701 | 0.7173 / 0.00701 | 0.7174 / 0.00702 |
| NACA2412; Re1000000; alpha4 | front015 | 0.7179 / 0.00697 | 0.7178 / 0.00698 | 0.7177 / 0.00699 | 0.7175 / 0.00700 |

NACA6208 at Re500000 with front005 has a monotone CD decrease from 0.04177 to 0.04142 across 180–240 nodes (last step -0.00005), contrasting with the earlier 160-node result 0.01479. This is a useful coarse-grid-outlier indication, without a justified accuracy or error-bound claim. At Re1000000 both profiles still show large irregular changes and a failure; no common panel-converged limit is established. The NACA2412 control CD ranges are 0.00002 (front005) and 0.00003 (front015), supporting localized sensitivity without proving physical accuracy. No profile is promoted to a production default.

## Mathematical cross-check and provenance

The independent audit imports no project implementation modules. It verifies the plan, executable and archived source hashes; byte-identical geometry and requested/effective node counts; fixed physical settings and command paths; case/configuration identities; saved-polar metadata; and accepted-label membership. Reports are computed directly from preserved files.

At Mach 0 the official CPDUMP and BLDUMP formulas imply Cp = 1 - (Ue/Vinf)^2. Both exports print Cp and Ue to five decimal places. With u the printed velocity and delta=0.000005, the exact serialization envelope is |Cp_printed + u^2 - 1| <= 2|u|delta + delta^2 + delta. A 1e-13 arithmetic allowance prevents floating-point evaluation noise from appearing as a mismatch. This envelope checks export consistency only; it never rejects or validates aerodynamic labels and is not a solver-error tolerance.

Combined: 102 fresh target attempts, 81 saved converged rows, 21 nonconvergences; 99 coordinate-matched exports and 20,080 surface nodes. All 81 accepted exports pass; three unconverged exports contain fused fixed-width fields that prevent this whitespace parser from reading them. The 18 other unconverged exports remain diagnostic evidence, not solutions.

Primary references: [official MIT XFOIL manual](https://web.mit.edu/drela/Public/web/xfoil/xfoil_doc.txt) and preserved official XFOIL source archive at `E:\my projects\capstone\tools\xfoil\Xfoil699src.zip` (`PANGEN`, `BLDUMP`, `CPDUMP`, `HKIN`). The exact experiment source hashes and all numerical audit values are in the companion JSON.

Official source archive SHA256: `940bdb5be4d0345a5062cfb430c90d1d9411f4db00ca283a48e5a1de940d08c7`. The four reviewed Fortran references match archive members line-for-line; their file bytes differ only in line endings.

The independent audit driver is preserved locally at `data/raw/panel-placement-001/independent_audit.py`; its byte hash is recorded in `panel-placement-001.json`.
