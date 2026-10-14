# Independent transition-window diagnostic audit

Checks 263 passed; 0 failed. 6/6 accepted. Training remains blocked.

| N | R | State | CL | CD | Transition | Upper window nodes | s bracket .0095 | s bracket .01 | Max posttransition Hk drop | Max posttransition Ue step |
|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 320 | 1.0 | success | 1.0474 | 0.02022 | 0.0086 | 11 | 0.00086 | 0.00085 | 4.453 | 0.14107 |
| 320 | 4.0 | success | 1.0498 | 0.01983 | 0.0083 | 12 | 0.00082 | 0.00082 | 2.952 | 0.13286 |
| 400 | 1.0 | success | 1.0486 | 0.02003 | 0.0088 | 13 | 0.00068 | 0.00068 | 2.116 | 0.11226 |
| 400 | 4.0 | success | 1.0497 | 0.01989 | 0.0084 | 14 | 0.00065 | 0.00065 | 3.612 | 0.11478 |
| 480 | 1.0 | success | 1.0487 | 0.01996 | 0.0088 | 16 | 0.00057 | 0.00057 | 2.355 | 0.09923 |
| 480 | 4.0 | success | 1.0496 | 0.01978 | 0.0086 | 17 | 0.00054 | 0.00055 | 2.184 | 0.09846 |

Full posttransition pairs, Cf separation/reattachment brackets, transition-ambiguous pairs, whole-surface statistics, reference-window comparisons, and input hashes are preserved in audit.json.

R1 same-N changes relative to the original window are CL -0.0013/0/+0.0002 and CD +0.00022/-0.00001/-0.00009 at N320/400/480. Narrowing is not uniformly beneficial. The R4 drag series .01983/.01989/.01978 is nonmonotone.

At N480, original R1 bracket spacing near x=.01 is .00059; narrowed R1 .00057 and narrowed R4 .00055. The .00002 R1 difference is at the conservative difference-rounding envelope. Stronger R also changes global point distribution: largest positive-Ue-side nose step is .33093 for narrowed R4 versus .15205 for narrowed R1 and .15673 for original R1. This nose diagnostic is not a posttransition rule violation.

Both finest-window cases retain fully posttransition Hk drops above 2 and Ue steps near .10. Their transition-adjacent Hk drops are still about 5 and are not erased by excluding rounding-ambiguous intervals.

Independent next-step recommendation: address reproducible source compilation and separate surface/wake capacity limits before further window tuning. First reproduce the existing source/settings in a recorded build, then test array changes as a separate controlled change. The commented IQX=1000/IWX=72 source option still caps wake beyond N567; choose wake capacity from NW=N/8+2 for the planned maximum N, and audit IVX/BL limits as well. No enlarged setting is promoted by this audit.

- One selected case does not verify the supported domain or establish an error bound.
- The fixed 36-node capped wake remains unresolved; fixed count does not fix wake coordinates.
- Current control changes both airfoil-side windows; no upper-only causal interpretation.
- R1 window comparison also changes timeout 15 to 30 seconds. R4 comparison additionally changes R.
- A Cf sign-change bracket is a rounded diagnostic, not a precisely located or physically validated reattachment.
- Global signed-flow jumps can occur near stagnation and are separate from upper posttransition screens.
- Dump x/s round to 5dp, Cf to 6dp, Hk to 3dp, and polar transition to 4dp.
- An arclength interval has rounding envelope +/- .00001; a difference between two such intervals has +/- .00002.
- The first transition-adjacent interval can be excluded from fully-posttransition statistics by rounding; it remains separately visible and unresolved.
- Cp/Ue algebra checks serialization only. Manual Hk/Ue rules are heuristics, not coefficient error bounds.
- No extrapolation combines different R/windows; current N ratios are unequal and may be rounding limited.
