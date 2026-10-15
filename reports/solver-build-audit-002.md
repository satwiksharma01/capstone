# Independent solver build and control audit

Date: 2026-10-15. Training remains blocked; numerical accuracy is unresolved.

The single evidence pass performed 1358 checks. No unresolved issues remain. Final controlled003 A/B builds are byte-identical with SHA256 `9204eb821cda1755421a824db69d95d316286272b3112add496ae9bbaf753926`. Both use 64-bit REAL and DOUBLE PRECISION, retain bounds checking, and contain exactly eight reviewed source changes. Unchanged baseline/toolchain source inventories reuse the prior audit and unchanged manifest hashes; the toolchain was not rehashed in full.

The final comparison covers **42 logical targets**: 16 reused baseline/unsupported attempts and 26 corrected controlled attempts. The two datasets preserve **68 actual attempts**, including all 14 unexpected post-solve bounds failures from rejected controlled002. Final selected outcomes are 29 saved targets, 12 expected malformed-WN rejections and one excluded unsupported baseline WN command. There are 30 accepted CPWR/DUMP export pairs, including the initial WN36 solve, with 13360 surface rows checked.

Same-process WN36→128 and fresh WN128 agree at all seven printed polar fields. All five controlled/baseline-DP comparisons agree in printed CL/CD. Final high-resolution controls exercise N800/1200/1600 and joint N1600/WN512; export counts, finite values, Mach-zero Cp/Ue print consistency and one fitted-chord wake endpoints pass. The final capacity probe independently counts headerless PSAV files as 80/1600/1600 for requested 80/1600/1601, with the final clamp explicitly reported.

Six reused N480 baseline attempts emit the original IWX36 cap warning. These warnings are retained explicitly in JSON; controlled comparisons hold their wake count at 36. An initial audit predicate incorrectly treated these known baseline messages as new-build failures. Only those six classifications were corrected from the cached evidence; the initial result is preserved in `audit-initial-classification.json`. No solver, tests or complete audit were repeated.

Rejected controlled001 retains the PANPLT S(0) failure. Rejected controlled002 retains the CPDISP wake-coordinate extent failure. Reproducible bytes, preserved equations, successful controls and coefficient agreement at printed precision do not demonstrate numerical accuracy, resolved transition gradients or a validated mesh plateau.
