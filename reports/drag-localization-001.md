# Current-flow drag localization 001

Recorded 2026-10-17. **112 independent checks pass with0 issues. Drag arithmetic is reproduced; the source of the terminal wake response remains unresolved. Training stays blocked.**

The checker uses complete current Mach0 primitives from four accepted procedures. It independently integrates linearly interpolated wall shear on each surface in the wind direction and reconstructs Squire–Young drag from the terminal wake momentum thickness, displacement thickness and edge velocity. Terminal CD matches the exported coefficient exactly in these four calculations; wall-friction agreement residuals are below3e-18. The selected arithmetic tolerance is not a propagated solver error interval.

| Case | CDF | Wake drag near s/c0.5 | Reported endpoint CD | Endpoint Ue/Qinf |
|---|---:|---:|---:|---:|
|N800_R2|0.0029046799|0.0415157205|0.0415155450|0.9922444|
|N1600_R2|0.0029053460|0.0416378925|0.0408835512|1.4779968|
|N1600_R4|0.0029011661|0.0415133046|0.0415144336|0.9916415|
|N1600_R8|0.0029059674|0.0416498638|0.0407812318|1.5919515|

The large reported-drag differences mostly develop in the downstream wake. N1600/R2 andR8 accelerate to about1.48 and1.59 times freestream at the last node, while N800/R2 andN1600/R4 remain near0.99. Their terminal momentum thicknesses also fall sharply. These are observed current states, not proof of a source defect or physical validity. Mid-wake drag values use the nearest original node and are localization samples, not exact common-station comparisons or alternate accepted drag labels.

A separately preregistered WN256→512 investigation retains the exact accepted N1600/R2 surface, geometry, physics, VACC0, ITER200 and resource limits. It will measure full wake spacing/flow changes, actual first spacing and endpoint drag, with explicit arclength stations and primitive interpolation. No low-variation station is substituted for reported CD, and no failed or uncertain value is filled with zero. See[bubble density](bubble-density-001.md) and[surface/wake evidence](stable-refinement-001.md).

![Current wake profiles](drag-localization-001.png)
