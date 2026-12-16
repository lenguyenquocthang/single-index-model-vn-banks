# Reconciliation with an earlier version of the study

| # | Earlier version prints | This repository | Effect |
|---|---|---|---|
| R1 | "Return" = ln Pₜ / ln Pₜ₋₁ (sheet TSLN) | Simple return Pₜ/Pₜ₋₁ − 1, 1,111 sessions | 8/12 betas > 1 instead of 0/12 |
| R2 | "Alpha" 0.02–0.60, α+β=1 for all banks | α 2.4–12.1 bps/day, \|t\| ≤ 2.0 | printed alpha is 1 − β |
| R3 | σ_M = 0.20%/day; entries like 0.0000045 labelled "%" | σ_M = 1.41%/day; entries are daily variances | absolute risk understated ≈ 7× |
| R4 | Text: VIB highest, VCB lowest mean return; Table 3.1.3: STB highest, TCB lowest | Daily means: VIB 15.3 bps highest, VCB 5.2 lowest | text right, table wrong (R1) |
| R5 | "Philippine and Vietnamese markets"; order TCB, STB, VIB, EIB, TPB, VPB | order STB, TCB, MBB, CTG, VPB, BID, TPB, HDB, VIB, ACB, VCB, EIB | wording from another study |
| R6 | TPB t(β)=0.028768; STB p(α)=0.000 with t(α)=0.80 | TPB t(β)=22.2; STB t(α)=1.50, p≈0.13 | print errors |
| R7 | "Jarque–Bera > α ⇒ cannot reject H0", H0/H1 swapped | all p < 0.001, normality rejected | wording only |
| R8 | 0.7 correlation rule among "independent" variables | one regressor; residual LM = 1,373 | replace argument |
| R9 | GMM listed as a method | OLS with HAC standard errors | state HAC |
| R10 | covariances "near 0" ⇒ no linear relation | scale of the log ratio ≈ 0.002 | do not infer from magnitude |
