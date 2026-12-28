"""Single-index model for 12 Vietnamese bank stocks against VN30, 2 January 2020 - 19 July 2024.

Estimates betas with HAC standard errors, splits total risk into systematic and specific parts,
tests residual independence and beta stability, and evaluates the Elton-Gruber-Padberg (EGP)
portfolio out of sample. Every number in the report and the presentation comes from the JSON file
written here.

Usage:  python run.py [--data ../data/prices_12_bank_stocks_vn30.xlsx] [--out results]
"""
import os
import argparse
import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.tsa.stattools import adfuller

warnings.filterwarnings("ignore", category=FutureWarning)

BANKS = ["ACB", "BID", "CTG", "EIB", "HDB", "MBB", "STB", "TCB", "TPB", "VCB", "VIB", "VPB"]
INDEX = "VN30"
LIMIT = 0.07          # HOSE daily price limit
TOL = 1e-4            # limit prices are rounded, so limit moves can exceed 7% by a hair
HAC_LAGS = 5          # Newey-West lags
YEAR = 252            # sessions per year
PERIODS = {"2020-2021": ("2020", "2021"), "2022": ("2022", "2022"), "2023-24": ("2023", "2024")}
SPLIT = "2022-12-31"  # last training session of the EGP portfolio


def load_returns(path):
    """Simple daily returns on a common sample; sessions beyond the daily limit are removed."""
    if not os.path.exists(path):
        raise SystemExit(f"{path} not found. The price data are not distributed: see data/README.md")
    price = pd.read_excel(path, sheet_name="Giá")
    price.columns = [str(c).strip() for c in price.columns]
    price = price.set_index("Date").sort_index()[BANKS + [INDEX]]
    if price.isna().any().any() or (price <= 0).any().any():
        raise ValueError("prices must be positive and complete")
    ret = price.pct_change().dropna()
    keep = (ret.abs() <= LIMIT + TOL).all(axis=1)
    return price, ret, ret[keep]


def ols(y, x, hac=True):
    model = sm.OLS(y, sm.add_constant(x))
    return model.fit(cov_type="HAC", cov_kwds={"maxlags": HAC_LAGS}) if hac else model.fit()


def single_index(r):
    m, out = r[INDEX], []
    var_m = m.var(ddof=1)
    lags = pd.concat([m, m.shift(1), m.shift(-1)], axis=1).dropna()
    lags.columns = ["m", "lag", "lead"]
    for b in BANKS:
        f = ols(r[b], m)
        beta, se = f.params[INDEX], f.bse[INDEX]
        dimson = ols(r[b].loc[lags.index], lags).params[["m", "lag", "lead"]].sum()
        out.append(dict(b=b, beta=beta, se=se, lo=beta - 1.96 * se, hi=beta + 1.96 * se, t_beta=f.tvalues[INDEX],
                        r2=f.rsquared, alpha_bps=f.params["const"] * 1e4, t_alpha=f.tvalues["const"],
                        tot=r[b].var(ddof=1) * 1e6, sys=beta**2 * var_m * 1e6, idio=f.resid.var(ddof=1) * 1e6,
                        dimson=dimson, blume=2 / 3 * beta + 1 / 3))
    return out


def lm_test(resid):
    """Breusch-Pagan LM test of cross-sectional independence."""
    c = resid.corr().to_numpy()
    pair = c[np.triu_indices(len(c), 1)]
    df = len(pair)
    lm = len(resid) * float((pair**2).sum())
    return dict(LM=lm, df=df, p=float(stats.chi2.sf(lm, df)), mean_corr=float(pair.mean()),
                max_corr=float(pair.max()), min_corr=float(pair.min())), c.round(2).tolist()


def sector_factor(r, bank):
    """Mean return of the other 11 banks, orthogonal to VN30."""
    return ols(r[[x for x in BANKS if x != bank]].mean(axis=1), r[INDEX], hac=False).resid.rename("sector")


def beta_stability(r, bank):
    """HAC Wald test that alpha and beta are equal in the three periods (beta restriction only)."""
    m = r[INDEX]
    x = pd.DataFrame({"m": m})
    for i, (a, z) in enumerate(list(PERIODS.values())[1:]):
        d = pd.Series(((r.index >= a) & (r.index <= f"{z}-12-31")).astype(float), index=r.index)
        x[f"d{i}"], x[f"dm{i}"] = d, d * m
    w = ols(r[bank], x).wald_test("dm0 = 0, dm1 = 0", use_f=False, scalar=True)
    return float(w.pvalue)


def egp_weights(train):
    """Elton-Gruber-Padberg ranking rule without short sales, risk-free rate set to zero."""
    var_m, rows = train[INDEX].var(ddof=1), []
    for b in BANKS:
        f = ols(train[b], train[INDEX], hac=False)
        rows.append((b, train[b].mean(), f.params[INDEX], f.resid.var(ddof=2)))
    d = pd.DataFrame(rows, columns=["b", "mu", "beta", "s2"])
    d["ratio"] = d.mu / d.beta
    d = d.sort_values("ratio", ascending=False).reset_index(drop=True)
    d["cut"] = var_m * (d.mu * d.beta / d.s2).cumsum() / (1 + var_m * (d.beta**2 / d.s2).cumsum())
    k = int((d.ratio > d.cut).cumprod().sum())
    if k == 0:
        raise ValueError("no stock passes the cut-off rate")
    d = d.iloc[:k]
    z = d.beta / d.s2 * (d.ratio - d.cut.iloc[-1])
    return pd.Series((z / z.sum()).to_numpy(), index=d.b)


def performance(x):
    mu, vol = x.mean() * YEAR, x.std(ddof=1) * np.sqrt(YEAR)
    return dict(ret=float(mu), vol=float(vol), sharpe=float(mu / vol))


def sharpe_difference(a, b, block=10, draws=2000, seed=0):
    """95% interval of the Sharpe difference from a circular block bootstrap."""
    rng, n, out = np.random.default_rng(seed), len(a), []
    pair = np.column_stack([a, b])
    for _ in range(draws):
        idx = np.concatenate([np.arange(s, s + block) % n for s in rng.integers(0, n, n // block + 1)])[:n]
        s = pair[idx]
        sr = s.mean(axis=0) / s.std(axis=0, ddof=1) * np.sqrt(YEAR)
        out.append(sr[0] - sr[1])
    return [float(q) for q in np.percentile(out, [2.5, 97.5])]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default="../data/prices_12_bank_stocks_vn30.xlsx")
    ap.add_argument("--out", default="results")
    args = ap.parse_args()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    price, full, r = load_returns(args.data)
    m = r[INDEX]
    res = dict(n=len(r), dropped=len(full) - len(r), span=[str(r.index[0].date()), str(r.index[-1].date())],
               sigM=float(m.std(ddof=1)))
    res["sim"] = single_index(r)
    resid = pd.DataFrame({b: ols(r[b], m, hac=False).resid for b in BANKS})
    res["lm"], res["c1"] = lm_test(resid)

    two, resid2 = [], {}
    for b in BANKS:
        f = ols(r[b], pd.concat([m.rename("m"), sector_factor(r, b)], axis=1))
        two.append(dict(b=b, beta=f.params["m"], sector=f.params["sector"], p=f.pvalues["sector"], r2=f.rsquared))
        resid2[b] = f.resid
    res["two"] = two
    res["lm2"], res["c2"] = lm_test(pd.DataFrame(resid2))

    res["sub"] = {k: [float(ols(r[b].loc[a:z], m.loc[a:z], hac=False).params[INDEX]) for b in BANKS]
                  for k, (a, z) in PERIODS.items()}
    res["stab_p"] = {b: beta_stability(r, b) for b in BANKS}

    res["desc"] = {}
    for c in BANKS + [INDEX]:
        x = r[c]
        jb = stats.jarque_bera(x)
        adf = adfuller(x, autolag="BIC")
        res["desc"][c] = dict(mean_bps=float(x.mean() * 1e4), vol_ann=float(x.std(ddof=1) * np.sqrt(YEAR)),
                              sk=float(stats.skew(x)), ku=float(stats.kurtosis(x, fisher=False)),
                              jb=float(jb[0]), jb_p=float(jb[1]), adf=float(adf[0]), adf_p=float(adf[1]))
    res["adf_price_p"] = float(adfuller(price[INDEX])[1])
    c = r[BANKS].corr().to_numpy()
    pair = c[np.triu_indices(12, 1)]
    res["corr"] = dict(min=float(pair.min()), max=float(pair.max()), mean=float(pair.mean()), above_half=int((pair > .5).sum()))
    res["equal_weight_sd"] = dict(portfolio=float(r[BANKS].mean(axis=1).std(ddof=1)), mean_stock=float(np.sqrt(r[BANKS].var(ddof=1).mean())))

    train, test = r.loc[:SPLIT], r.loc[SPLIT:].loc[lambda d: d.index > SPLIT]
    w = egp_weights(train)
    lines = {"EGP": (test[w.index] * w).sum(axis=1), "EW": test[BANKS].mean(axis=1), INDEX: test[INDEX]}
    res["egp"] = dict(weights=w.to_dict(), perf={k: performance(v) for k, v in lines.items()},
                      sharpe_diff_ci=sharpe_difference(lines["EGP"], lines["EW"]), n_train=len(train), n_test=len(test))
    res["eq"] = dict(d=[str(x.date()) for x in test.index], **{k: (1 + v).cumprod().round(4).tolist() for k, v in lines.items()})

    with open(out_dir / "sim_results.json", "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, default=float)
    print(pd.DataFrame(res["sim"]).set_index("b").round(3).to_string())
    print("LM", res["lm"], "\nLM with sector factor", res["lm2"], "\nEGP", res["egp"])


if __name__ == "__main__":
    main()
