# Independent review of provisional numerical criteria

Reviewed 2026-10-15. Proposal: [numerical-accuracy-proposal.md](numerical-accuracy-proposal.md). This review does not freeze criteria, establish a numerical bound, or clear training.

## Required mathematical clarification

The constant-r formulas are correct for a convergent leading-order sequence, but "constant-r, monotone" is insufficient. Require finite values, r > 1, nonzero resolved differences of the same sign, **positive observed p**, a positive well-conditioned denominator r^p-1, and evidence that the sequence is asymptotic. Reject p <= 0 rather than turning its denominator positive with an absolute value. For example, finest/medium/coarsest values 3/1/0 at r=2 are monotone but give p=-1 and the proposal's U_mesh_est=-5, which cannot represent uncertainty.

Independent reproduction of [NASA's spatial-convergence example](https://www.grc.nasa.gov/www/wind/valid/tutorial/spatconv.html), with .97050/.96854/.96178 and r=2, gives p=1.7861695922, extrapolate=.9713003333 and absolute finest-grid GCI estimate=.0010004167. The proposal's absolute formulation avoids dividing by CL near zero. The source recommends at least r=1.1 and a safety factor 1.25 for three or more grids; neither supplies a rigorous bound or confidence level.

## Scope of the proposed budgets

CL=.005 and CD=.00010 are defensible **provisional engineering allocations** relative to the draft surrogate targets. They are not source-derived aircraft requirements. Ratios to a surrogate MAE target do not produce a per-point safety guarantee. Before freezing them, define these as total per-point numerical targets and specify disposition of input/spline, mesh/wake, iteration, and saved-rounding components. Missing components cannot pass by being omitted. Physical transition/model uncertainty remains separately recorded.

The polar rounding arithmetic is correct: single-output half steps .00005 CL and .000005 CD; two-output difference envelopes .00010 CL and .000010 CD. Equal printed results cannot establish a smaller total numerical error. In the latest 0008 N320/400/480 series the last CD change is .00001, exactly the two-output rounding envelope, and refinement ratios are unequal. Do not compute constant-r p/GCI from this series.

Surface-panel count is not the number of points in a two-dimensional volume grid. Do not use sqrt(N_coarse/N_fine) merely because the physics is two-dimensional. Actual contour spacing, boundary-layer direction, and the separately capped wake require a justified discretization measure. The 36-node wake count stays fixed at N272/320/400/480, while wake coordinates can change. A surface refinement plateau alone leaves wake error unresolved.

## Benchmarks

[McCroskey, NASA TM-100019](https://ntrs.nasa.gov/api/citations/19880002254/downloads/19880002254.pdf), minimum-drag discussion on printed pages 1-8/1-9, supports the stated approximately +/- .0003 experimental correlation context. It does not set a transferable numerical tolerance, uncertainty at every incidence, or bounds for other airfoils. The proposal already makes this distinction.

[Gregory and O'Reilly, ARC R&M 3726](https://naca.central.cranfield.ac.uk/bitstream/handle/1826.2/3003/arc-rm-3726.pdf?sequence=1), printed pages 4-5, supports the estimated 1% maximum-lift and up-to-3% smallest-drag measurement errors and the choice of definitive free-transition Session II. Session I had incidence-indicator slippage up to half a degree. Session II Re=1.44M is a useful candidate, but finite tunnel Mach, actual geometry, corrections, transition/turbulence, and digitization uncertainties must be reconciled. These experiments can assess physical-model agreement after numerical verification; they cannot resolve the present 6208 numerical branches by themselves.

## Verdict

Proceed with the proposal as a provisional research contract after adding the p>0/convergence guard and clarifying a total numerical budget. Freeze it before any new acceptance campaign or model selection. Existing high-resolution results remain exploratory. The unresolved 6208 failures, 0008 post-transition gradients, wake sensitivity and absent matched independent reference still prevent an accuracy-gate pass.

The required clarification above was applied to the revised proposal and independently reviewed before publication. The proposal remains unfrozen and the training gate remains blocked.
