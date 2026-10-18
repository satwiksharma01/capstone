# Same-angle reentry 001

Completed and audited2026-10-18. **All five prescribed six-call procedures are accepted. The independent raw audit passes127832 checks with0issues:30actual ALFA calls and449logged Newton updates. Numerical accuracy remains unresolved; training stays blocked.**

Each procedure starts cold at its unchanged NACA6208/Re500000/alpha-4/Mach0/R2/VACC0 calibration settings, frozen81-points-per-side geometry, upper window0.005-0.02 and lower0.005-0.05, Ncrit9 and XTR1/1. It then makes five additional identical ALFA-4 calls in the same process. Calls1-5 are required seeds; call6 is the only target. All six calls were frozen before launch, without retries or selection. ITER200, EPS1=1e-4 and3600s per-call allowance remain unchanged; setup/finalization allowance is120s. Each call after the cold call executes exactly one logged update: the count is449, not the6000-update sum of caps.

Every first DXPR field, before export and surface export matches its authoritative accepted cold control byte for byte. Original [joint calibration controls](joint-refinement-001.md) are retained; sixth-call values do not silently replace them.

| N/WN | Actual updates | CL6-CL1 | CD6-CD1 | Current RMS1 -> RMS6 |
|---|---:|---:|---:|---:|
| 400/128 | 42+5x1 | +2.266468e-11 | -7.210482e-13 | 5.6476e-07 -> 4.9250e-15 |
| 600/192 | 56+5x1 | -3.695572e-12 | +6.483286e-13 | 4.0789e-07 -> 5.1089e-15 |
| 800/256 | 123+5x1 | +1.514617e-08 | -2.527410e-09 | 7.3210e-05 -> 1.1102e-06 |
| 1000/320 | 93+5x1 | -3.605041e-11 | +1.305701e-11 | 1.0616e-05 -> 8.7217e-15 |
| 1200/384 | 110+5x1 | -1.243089e-11 | +6.699016e-13 | 1.0633e-06 -> 1.8964e-07 |

The largest observed first-to-sixth absolute changes are CL1.514617e-8 and CD2.527410e-9, at800/256. The compact JSON also retains every consecutive change and each coefficient's maximum departure from call1, so cancellation between calls is visible. These are measured command-reentry sensitivities at five selected grids, not remaining-iteration error bounds. Reentry invokes the existing setup/update path under the same EPS criterion; this is not a stricter-tolerance experiment, proof of an exact root, or branch uniqueness. RMS values belong to their current call, including800/256 and1200/384 which do not finish at arithmetic-floor RMS.

All30current DXPR fields, per-call logs, step metadata and immutable cumulative polar snapshots are retained and individually hashed in the [compact ledger](same-angle-reentry-001.json). Repeated-angle occurrence i belongs to call i; no deduplication or earlier-row substitution is used. The independent auditor checks actual update/log slices, current flags/RMS, complete pressure and moment integration, wall-shear and Squire-Young drag correspondence, terminal momentum and original station identities. Those arithmetic/integrity checks do not bound the flow-solution error. Full arrays and checks remain in the [archived complete audit](../data/raw/same-angle-reentry-001/independent-audit/audit-workspace/accuracy-goal-001/same-angle-independent-audit.json).

The separate [full spacing-profile assessment](../data/raw/same-angle-reentry-001/independent-audit/audit-workspace/accuracy-goal-001/spacing-profile-findings-001.md) uses all five original joint cold fields and a source-chosen nominal h=1/(N-1), with no coefficient fit or scalar-h acceptance cutoff. On the common interpolation grid, surface95th-percentile q-ratio defects decrease0.166%->0.0191%, while localized TE maxima decrease15.34%->6.10%; wake maxima decrease1.357%->0.288%. Excluded midpoint-support ends and first/last intervals are retained separately. These diagnostics support investigating the joint path; they do not establish uniform geometric similarity or an error interval. The already-seen1600/512 pilot supplies geometry labels only.1450/464 remains withheld and unrun.

Next, freeze and independently review the local empirical interval/prediction method before observing1450/464. Keep input/spline representation, fixed wake offset/length and drag extrapolation, branch/history, iteration and arithmetic/conditioning components separate. The original cold Re1M/1600/512 failure remains recorded with null coefficients. The separate Re1M initialization path has stopped before its target, with accepted0 and target state `not_attempted` in its terminal summary; its separate independent audit passes17,057 checks with0issues and it does not replace the failed cold control. See the [recovery plan](../tasks/numerical-accuracy-recovery-plan-001.md). The original135-condition grid and further coverage requirements, proposed total |CL error|<=0.005/|CD error|<=0.00010 allocations, seven-step plan and training block remain unchanged. This selected-case checkpoint does not complete steps2-7.

The [audit workspace instructions](../data/raw/same-angle-reentry-001/independent-audit/audit-workspace/README.md) describe a fresh-C reproduction using the retained read-only raw/build inputs. Publication staging does not itself mean that reproduction or the overall numerical-accuracy gate has passed.

Publication checkpoint: fresh-C archived-workspace reproduction passes127,832 checks/0issues with exact audit-JSON equality; its result and logs are retained beside the archived workspace.
