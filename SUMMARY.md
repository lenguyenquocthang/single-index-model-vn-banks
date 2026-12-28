# One-page summary

**Question.** How much of each bank stock's variance is market (VN30) risk, and does a single-index model support optimal portfolio selection?

**Data.** 12 bank stocks and VN30, daily closes, 2 Jan 2020 – 19 Jul 2024; simple returns, 1,111 sessions after removing 23 sessions with moves beyond the ±7% limit (prices not fully adjusted for corporate actions).

**Finding 1.** 8 of 12 banks have beta above 1 (STB 1.39, TCB 1.30, MBB 1.25, CTG 1.24, VPB 1.23); ACB, EIB, VCB and VIB sit below 1. $R^2$ ranges from 0.11 to 0.71.

**Finding 2.** Residuals are cross-correlated (LM 1,373, df 66); a sector factor helps (LM 559) but does not remove the dependence.

**Finding 3.** Betas change significantly across subperiods for 8 of 12 banks; the Elton–Gruber–Padberg (EGP) optimal portfolio (Sharpe 0.96) does not beat equal weight (1.39) or VN30 (1.05) out of sample, and the difference is not significant.

**Implication.** Use a sector-factor structure for the covariance of Vietnamese bank stocks and re-estimate betas by period.
