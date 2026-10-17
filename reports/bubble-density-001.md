# Stronger shared density-attraction comparison 001

Recorded 2026-10-17. **Both R4/R8 whole procedures converge and pass the preregistered local-density screen. Accuracy remains unresolved; training stays blocked.**

Each new arm changes only the shared PPAR R command from the accepted N1600/R2/WN256/Re500000/alpha−4 control. Exact input geometry, broad windowsXT0.005–0.02/XB0.005–0.05, coldVACC0, Mach0/Ncrit9/XTR1/1, ITER200 and1800-second ALFA limit remain fixed. Shared R changes both windows, global point distribution and induced wake spacing. It is not a uniform refinement family.

| R | CL | CD | Iterations | Sharp fixed-band maximum Hk drop | First wake ds/c |
|---:|---:|---:|---:|---:|---:|
|2|0.1442806754|0.0408835512|99|25.40189|0.000822510|
|4|0.1442106836|0.0415144336|126|26.56549|0.000964879|
|8|0.1443312541|0.0407812318|95|27.79247|0.001058495|

In both fixed bands, min/max adjacent surface ds/c decrease and original-adjacent pair counts do not decrease, meeting the frozen density screen. The sharp0.0175–0.0205 band nevertheless retains only16/16/17 nodes forR2/R4/R8. Its maximum ds/c decreases just0.00019332→0.00018932→0.00018733, while the maximum Hk drop increases25.40→26.57→27.79. R4's transition-relative band omits the larger upstream pair; its smaller17.78 value must not be interpreted as resolving that whole feature.

Wake first spacing grows0.00082251→0.00096488→0.00105849 and indexed normalized coordinates shift by up to0.0240/0.0385. CD still varies by about0.00073 betweenR4/R8. A smaller local spacing and accepted targets have not established convergence of lift/drag or justified a numerical interval.

The independent audit passes20,544 checks with0 issues, preserving exact control/result/input/geometry/build/source identities, all per-call diagnostics/current states, labelled actualR, coefficient/polar correspondence, complete failures and the preregistered screen separately from solver acceptance. Raw evidence and the full independent workspace are retained in data/raw/bubble-density-001. The original scope, Re1M difficult condition and proposed totalCL0.005/CD0.00010 budgets remain unchanged and unfrozen.

Independent [drag localization](drag-localization-001.md) finds a terminal wake acceleration inR2/R8, whereasR4 remains close to freestream there. That observation motivates a separately frozen one-commandWN256→512 comparison at the identical N1600/R2 surface. It does not yet identify a defect, a unique nonlinear branch or an accurate case.
