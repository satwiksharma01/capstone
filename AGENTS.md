# Capstone development

Formal title: AI-Based Real-Time Aerodynamic Prediction and Optimization of Airfoils Using Surrogate Modeling.

Use Ponytail: implement the smallest complete slice. Follow the user's Karpathy guidelines: state assumptions, keep the solution simple, make surgical changes, and verify against explicit success criteria. Use the installed agent-skills incremental implementation and test-driven development workflows.

- Run `python -m unittest discover -s tests -v` after behavioral changes.
- Preserve raw solver evidence and failed cases. Never fabricate aerodynamic labels or replace missing values with zero.
- Use geometry groups for later dataset splits. Do not claim surrogate accuracy before training and held-out evaluation.
- Working Obsidian notes: `D:\obsidian\capstone`. Update its status and milestone evidence after a working session.
- Build/query the Graphify graph in `graphify-out/`; generated graph files stay out of Git.
- Do not publish or push this repository without the user's instruction.

## Mandatory aerospace accuracy policy

The user confirmed on 2026-10-12 that mathematical accuracy must not be compromised and errors must be accounted for. Simplicity, speed and schedule do not override this requirement.

- Before bulk labels or training, verify reference equations, units, coefficient/sign conventions, angle conversion, normalization and geometry conventions against independent worked values or justified analytic cases. Implementation-mirroring tests and solver convergence alone do not establish correctness.
- Track geometry/input error, solver numerical error, saved-output rounding, surrogate generalization error, and physical-model/experimental uncertainty separately. Transition assumptions are model uncertainty. Mark each component measured, defensibly bounded, or unresolved; missing uncertainty is never zero.
- Use appropriate numerical precision and explicit, justified tolerances. Record rounding and conditioning limits; never promise exact or zero-error aerodynamic predictions.
- Freeze application-specific acceptance criteria before model selection and final optimization. Mean error alone is insufficient: inspect tails, worst cases, domain boundaries and failures. Do not loosen criteria to make results pass.
- Verify baseline and candidate under matching reference settings. A claimed drag gain and lift feasibility must survive justified error intervals for the actual cases. Global surrogate MAE and the small pilot's panel differences are not local error bounds. If uncertainty prevents a conclusion, report it as unresolved.
- Keep numerical verification, agreement with the reference solver, and physical validation distinct. Follow `D:\obsidian\capstone\3 technical\capstone validation plan.md` and the recorded accuracy-policy decision.

## Numerical accuracy gate before training

On 2026-10-13 the user explicitly set numerical accuracy as the next target and prohibited starting training until it is demonstrated. Do not train a surrogate or mark the reference-data gate passed based on convergence counts alone. Require independently checked equations/conventions, measured local mesh resolution, stable refinement/iteration behavior over the declared supported domain, and frozen justified numerical acceptance/error criteria. Preserve failures and distinguish numerical verification from experimental/physical validation. Until this evidence is complete, training is blocked.
