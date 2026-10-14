# Provisional numerical-accuracy criteria and benchmark plan

Prepared 2026-10-13; independently reviewed and clarified 2026-10-15. The user authorized proposing limits from benchmark evidence. This proposal is **not a demonstrated error bound, a physical-validation claim, or permission to train**. Register the reviewed criteria and new study plan before the next acceptance study; earlier runs remain exploratory evidence.

## Proposed numerical targets

For every assessed airfoil/operating point, propose total absolute numerical uncertainty targets of **0.005 in CL** and **0.00010 in CD (one drag count)**. Include geometry/input and spline error, surface and wake discretization, iteration, and saved-output rounding; each unresolved component prevents a pass. Use absolute CL error because relative error is ill-conditioned near zero lift. These are engineering allocations: 10% of the current draft surrogate CL MAE target (0.05), and 5% of its CD MAE target (0.002). They keep reference-label numerical uncertainty materially smaller than the later surrogate targets. Neither the allocations nor the surrogate targets are certified requirements; review and freeze them before acceptance or model selection.

Benchmark context supports keeping numerical uncertainty below experimental scatter, but cannot prescribe an application-specific budget. McCroskey's [NASA TM 100019](https://ntrs.nasa.gov/citations/19880002254) summarizes subsonic minimum-drag correlations with scatter around +/-0.0003 over its stated Reynolds range. This concerns experimental aerodynamic evidence, not our mesh error, all angles of attack, or a transferable per-case bound. The proposed one-count numerical budget is below that scale. No comparable source-derived universal CL limit was established; 0.005 remains an explicit engineering allocation.

Saved-polar half steps are already known: CL 0.00005 and CD 0.000005. A difference between two independently rounded outputs has a rounding envelope of +/-0.0001 in CL and +/-0.00001 in CD. Equal printed values therefore do not show zero numerical error.

## Error assessment

Follow [NASA's spatial-convergence tutorial](https://www.grc.nasa.gov/www/wind/valid/tutorial/spatconv.html): use at least three systematically refined meshes with unchanged generation parameters, inspect actual spacings and asymptotic behavior, and separate iteration and rounding effects. NASA suggests refinement ratios at least 1.1. For a constant-r sequence with f1 finest, require finite, resolved, same-sign successive differences, r > 1, positive observed p, a positive well-conditioned denominator r**p - 1, and evidence of an asymptotic regime before using:

```
p = ln((f3-f2)/(f2-f1)) / ln(r)
f_extrap = f1 + (f1-f2)/(r**p - 1)
U_mesh_est = 1.25 * abs(f1-f2)/(r**p - 1)
```

The 1.25 safety factor follows NASA's three-grid GCI example. These are conditional estimates, not rigorous bounds. Monotonicity alone is insufficient: f1=3, f2=1, f3=0, r=2 gives p=-1 and an invalid negative estimate. Do not apply this constant-r formula to unequal ratios, oscillatory sequences, differences dominated by printed rounding, or different mesh families. A fourth level helps check the estimate independently. Define h using the relevant measured spacing and refinement behavior; surface panel counts do not justify the square-root-of-count rule for two-dimensional volume meshes. No GCI estimate is claimed for the current unequal-ratio, rounding-limited XFOIL sequence.

The [XFOIL manual](https://web.mit.edu/drela/Public/web/xfoil/xfoil_doc.txt) describes automatic local upwinding, so do not assume second-order convergence. Its post-transition Hk drop 1 and Ue/Vinf change 0.05 guidance are diagnostic screens, not CL/CD tolerances. Changing R or its window changes the mesh family; do not combine R=0.2/1/4 results into one extrapolation.

Keep the ledger components separate. A total numerical interval can be constructed only when the constituent intervals have defensible interpretations. Summing observed sensitivities does not convert them into rigorous bounds. No root-sum-square combination without an uncertainty model. Physical-model/transition effects stay outside the numerical budget.

## Smallest next experiment

1. Probe the official binary's higher-node capacity in isolated runs. Check requested versus exported surface-node counts and all warnings before extending a validation guard. No production setting changes.
2. Freeze one mesh family and 3+ feasible levels. Include NACA0008/Re1M/alpha10, unresolved NACA6208/Re0.5M and Re1M/alpha-4, plus the NACA2412/Re1M/alpha4 control. Measure local spacing on both sides near each actual transition/bubble, not merely total nodes. Keep geometry sampling and physical inputs fixed.
3. Check higher coordinate sampling and iteration sensitivity separately. Preserve failures and irregular branches. Neither lower drag nor a converged row determines which branch is accurate.
4. Apply the method across the existing proposed verification grid and difficult cases once the local strategy is justified. Do not silently shrink the domain to obtain a pass. A tested grid alone does not prove a continuous envelope; document how intermediate and boundary behavior are checked.

Training remains blocked until the reviewed criteria, scope and protocol are frozen; local refinement and relevant numerical errors are assessed; all required cases meet the criteria; and any unresolved cases or unavailable uncertainty receive an explicit justified disposition. A missing estimate is unresolved rather than a pass. Physical validation is a separate workstream and claim.

## Experimental benchmark workstream

- [Gregory and O'Reilly, ARC R&M 3726](https://naca.central.cranfield.ac.uk/bitstream/handle/1826.2/3003/arc-rm-3726.pdf?sequence=1): clean/free-transition NACA0012 data at Re=1.44M are within the proposed Reynolds range. Select definitive Session II results, reconcile geometry/angle/Mach and measurement conventions, and record digitization uncertainty. The report estimates about 1% error on maximum lift and up to 3% on minimum drag, while identifying larger stall/three-dimensional-flow limitations. These estimates are not universal per-point uncertainty bars.
- [Ladson, NASA TM 4074](https://ntrs.nasa.gov/citations/19880019495): primary NACA0012 data, Re=3-12M and Mach=0.05-0.36, with transition information. Useful supplementary benchmark evidence; outside the current Reynolds range.
- [TMR NACA0012 validation case](https://tmbwg.github.io/turbmodels/naca0012_val.html): official successor linked by NASA, Re=6M, approximately incompressible with mostly turbulent boundary layers. It cannot directly validate the present Re=0.5-2M, Mach0, free-transition labels. Report model/settings mismatch rather than adjusting transition to fit measurements and calling that numerical verification.

No user input is needed for the capacity probe or numerical diagnosis. The user has authorized proposing criteria. If a particular aircraft task or supervisor rubric is later supplied, assess the proposed limits against its required lift feasibility and minimum meaningful drag improvement before accepting optimization claims.
