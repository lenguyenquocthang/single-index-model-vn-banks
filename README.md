# Systematic Risk of Vietnamese Bank Stocks: Single-Index Model vs VN30, 2020–2024

Sharpe's single-index model (SIM) for **12 listed bank stocks against VN30 (2 Jan 2020 – 19 Jul 2024, 1,111 daily sessions)**, with HAC inference, residual-dependence tests, subperiod stability and an out-of-sample test of the Elton–Gruber–Padberg (EGP) portfolio. Part of my [quant portfolio](https://github.com/lenguyenquocthang/quant-portfolio).

**Pages:** [Landing](https://lenguyenquocthang.github.io/single-index-model-vn-banks/) · [Scroll presentation](https://lenguyenquocthang.github.io/single-index-model-vn-banks/presentation/) · [Research report](https://lenguyenquocthang.github.io/single-index-model-vn-banks/report/)

## Model

$$r_{it}=\alpha_i+\beta_i\,r_{Mt}+\varepsilon_{it},\qquad \sigma_i^2=\beta_i^2\sigma_M^2+\sigma_{\varepsilon i}^2,\qquad r_{it}=\frac{P_{it}}{P_{i,t-1}}-1$$

Sessions on which any series moves beyond the HOSE ±7% daily limit (price-adjustment days for corporate actions) are removed (23 sessions). Betas by OLS with Newey–West (5 lags) standard errors; Dimson ($t\pm1$) and Blume ($\tfrac23\beta+\tfrac13$) adjustments; Breusch–Pagan $LM=T\sum_{i<j}\hat\rho_{ij}^2\sim\chi^2(66)$ for residual cross-correlation; two-index model with an orthogonalised other-banks factor; EGP trained to 2022, tested 2023–Jul 2024 with a block bootstrap for the Sharpe difference.

## Main findings
| Item | Result |
|---|---|
| Betas | 8 of 12 exceed 1: STB 1.39, TCB 1.30, MBB 1.25, CTG 1.24, VPB 1.23, BID 1.14, TPB 1.08, HDB 1.05; ACB 0.78, VIB 0.83, VCB 0.74, EIB 0.57 |
| Risk split | $\sigma_M=1.41\%$/day; $R^2$ from 0.11 (EIB) to 0.71 (MBB) |
| Alpha | Positive for all banks (2.4–12.1 bps/day); only MBB and VIB reach $\lvert t\rvert\approx2$, not enough with 12 tests |
| Residuals | $LM=1{,}373$, $p\approx10^{-243}$: SIM independence rejected; sector factor significant for 11/12 banks and cuts $LM$ to 559 |
| Stability | Betas move across 2020–21, 2022, 2023–24 (e.g. VIB 0.50 → 1.18 → 1.07, EIB 0.45 → 0.50 → 0.94) |
| EGP out of sample | Sharpe 0.96 vs 1.39 (equal weight) and 1.05 (VN30); difference CI [−0.97, 0.09] contains 0 |

## Limitations
All 12 stocks are VN30 members (large-cap selection) and VN30 contains these banks, so betas carry a mechanical component. The out-of-sample window is 19 months. Statistical associations only, not investment advice. The report appendix and `ERRATA.md` reconcile these results with the tables printed in an earlier version of the study.

## Repository
| Path | Content |
|---|---|
| `presentation/` | Scroll presentation following the full study (VI/EN, light/dark) |
| `report/` | Research report (VI/EN) with reconciliation appendix |
| `data/` | Daily closing prices of 12 banks and VN30, plus the series printed in the earlier version |
| `reestimation/` | Python code and results (JSON, figures) |
| `ERRATA.md`, `SUMMARY.md` | Reconciliation with the earlier version; one-page summary |

```bash
cd reestimation && pip install -r requirements.txt
python run.py --data ../data/prices_12_bank_stocks_vn30.xlsx --out results
python make_figures.py
```

Academic analysis, not investment advice.
