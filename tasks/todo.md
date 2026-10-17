# Numerical accuracy goal checklist

- [x] 1. Complete and independently check the full corrected-build stability study.
- [ ] 2. Resolve difficult-case instability/right censoring, including6208/Re1M/alpha−4.
- [ ] 3. Complete independent equation/convention/precision checks.
- [ ] 4. Establish systematic stable surface/wake and coordinate refinement families.
- [ ] 5. Justify, independently review and validate per-case numerical intervals.
- [ ] 6. Freeze and pass acceptance across the original scope and coverage requirements.
- [ ] 7. Publish locally the complete evidence demonstration and pass the requirement-by-requirement completion audit.

Training stays blocked. Goal remains active until numerical accuracy is demonstrated; partial milestones do not redefine completion. Full acceptance/verification details and dependencies are in plan.md.

Checkpoint2026-10-17: study002 completed16 cells and passed182282 independent checks; reports and figures retained. Local equation probes pass49 assertions and69 independent audit checks, but full step3 remains incomplete. Lower-window candidate was censored at99iterations; a separately frozen watchdog-only repeat is active. No scope or numerical budget was narrowed.

Follow-up checkpoint 2026-10-17: widened R1 completed200 iterations without convergence (last RMS1.814) under the separate1800s allowance. The combined independent audit passes3902 checks/0issues; fixed-band setup spacing improves but no coefficient-error interval is established. R1.5/R2 is now running under the independently reviewed frozen protocol. Latest full repository suite:115 tests pass. [Window/resource evidence](<E:/my projects/capstone/reports/transition-coverage-001.md>). Training remains blocked.

R2 checkpoint 2026-10-17: R1.5 completes200 iterations without convergence; R2 saves a target after123 iterations. Independent audit3743 checks/0issues. Lower Hk drop42.97 remains unresolved as a resolution diagnostic. The reviewed N400/N1600, WN128/WN512 and separate Re1M matrix is running; no accuracy pass or domain narrowing. [Density comparison](<E:/my projects/capstone/reports/density-stability-001.md>). Training remains blocked.

Pressure-integration checkpoint 2026-10-17: six current fields pass 185 independent checks with 0 issues; largest lift/moment agreement residual is 1.44e-15. This verifies exported-pressure integration and force rotation only. ALFA conversion inside the flow solution, Reynolds/length input, actual formatting boundaries and solver conditioning remain open. The selected arithmetic tolerance is not a certified error bound. The five-case surface/wake/Re1M investigation continues; full scope and proposed budgets remain unchanged. [Pressure integration evidence](<E:/my projects/capstone/reports/numerical-conventions-003.md>). Training remains blocked.

Refinement/convention checkpoint 2026-10-17: stable-refinement-001 completes all five new arms and passes19,737 independent checks/0issues. Four mesh/wake arms converge; Re1M completes200 iterations without convergence. N800→1600 drag changes0.000632, exceeding the proposed total drag budget; the family does not support an error estimate. Actual format checks cover728 fields (audit1042/0issues); local Reynolds assertions45 and precision checks2 pass (audit38/0issues). Off-chord normalization is checked and116 repository tests pass. Next address concentrated bubble resolution and angle-input runtime verification; all remaining full-scope accuracy requirements and training block remain. [Refinement evidence](<E:/my projects/capstone/reports/stable-refinement-001.md>) · [Convention evidence](<E:/my projects/capstone/reports/numerical-conventions-004.md>).
