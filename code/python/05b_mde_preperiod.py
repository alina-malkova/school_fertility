"""Minimum detectable effect for the Florida design, using ONLY 2010-2019 births (author approval
2026-12-14, plan §9-4).  Data are truncated to <= 2019 at load; no post-2019 birth is read.

Main spec (plan §6 as amended 2026-12-14): log GFR_ct = a_c + l_t + sum_k th_k (X_c x 1[t=k])
   + b_ant S_c 1[t=T] + b S_c 1[t in {T+1,T+2}] + e,  WLS weights women 15-44 in 2019,
   X = ln median income, BA+ share, ln density (ACS 2015-19), S = ACS 2018-22 K-12 private share (pp).
Placebo event years T = 2015, 2016, 2017 (post = T+1..T+2, sample 2010..T+2, mirrors 2023 / 2024-25).
MDE (80% power, 5% two-sided) = (t_.975 + t_.80; df=66) x SE, SE from:
   (i) county-clustered CR1;  (ii) randomization: SD of b over 2,000 permutations of S across counties.
Reported per 10 pp of S, in % of GFR (100 x 10 x b), and scaled to the p10-p90 exposure gap.
Also runs PSS exposure and the specification without covariates, for comparison.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / "data" / "clean"
b = pd.read_csv(C / "fl_births_county_year.csv")
b = b[(b.year >= 2010) & (b.year <= 2019)]                       # <-- hard truncation
w = pd.read_csv(C / "fl_women1544_county_year.csv")[["fips", "year", "women1544"]]
d = b.merge(w, on=["fips", "year"])
d["lgfr"] = np.log(1000 * d.births / d.women1544)
e = pd.read_csv(C / "fl_exposure_county.csv").set_index("fips")
cov = pd.read_csv(C / "fl_covariates_county.csv").set_index("fips")
wt19 = w[w.year == 2019].set_index("fips").women1544
assert d.year.max() <= 2019


def fit(df, S, T, covs=True, Sperm=None):
    df = df[df.year <= T + 2].copy()
    s = (Sperm if Sperm is not None else S).reindex(df.fips).values
    yrs = sorted(df.year.unique())
    cols = [(df.year == T).astype(float) * s, df.year.isin([T + 1, T + 2]).astype(float) * s]
    for y in yrs[1:]:
        cols.append((df.year == y).astype(float))
        if covs:
            for v in cov.columns:
                cols.append((df.year == y).astype(float) * cov[v].reindex(df.fips).values)
    X = np.column_stack(cols)
    W = wt19.reindex(df.fips).values.astype(float)
    W = W / W.mean()
    # absorb county FE by weighted within-transformation
    g = df.fips.values

    def demean(M):
        M = np.asarray(M, float).reshape(len(df), -1)
        out = M.copy()
        for f in np.unique(g):
            i = g == f
            out[i] -= np.average(M[i], axis=0, weights=W[i])
        return out
    Xd, yd = demean(X), demean(df.lgfr.values).ravel()
    sw = np.sqrt(W)
    beta, *_ = np.linalg.lstsq(Xd * sw[:, None], yd * sw, rcond=None)
    if Sperm is not None:
        return beta[1]
    u = yd - Xd @ beta
    bread = np.linalg.pinv((Xd * W[:, None]).T @ Xd)
    G = np.unique(g)
    meat = sum(np.outer(Xd[g == f].T @ (W[g == f] * u[g == f]), Xd[g == f].T @ (W[g == f] * u[g == f])) for f in G)
    n, k = Xd.shape[0], Xd.shape[1] + len(G)
    V = bread @ meat @ bread * (len(G) / (len(G) - 1)) * ((n - 1) / (n - k))
    return beta[1], np.sqrt(V[1, 1]), beta[0]


rng = np.random.default_rng(20261214)
mult = stats.t.ppf(0.975, 66) + stats.t.ppf(0.80, 66)
out = []
for Sname in ["priv_acs", "priv_pss"]:
    S = e[Sname]
    gap = S.quantile(.9) - S.quantile(.1)
    for covs in [True, False]:
        for T in [2015, 2016, 2017]:
            bb, se, bant = fit(d, S, T, covs)
            perm = [fit(d, S, T, covs, Sperm=pd.Series(rng.permutation(S.values), index=S.index)) for _ in range(2000)]
            sd_ri = np.std(perm, ddof=1)
            out.append(dict(exposure=Sname, covariates=covs, placebo_T=T,
                            placebo_b_pct_per10pp=1000 * bb, se_cr1_pct_per10pp=1000 * se,
                            mde_cr1_pct_per10pp=1000 * mult * se, mde_ri_pct_per10pp=1000 * mult * sd_ri,
                            p10_p90_gap_pp=gap, mde_cr1_pct_p10p90=100 * mult * se * gap,
                            placebo_p_ri=np.mean(np.abs(perm) >= abs(bb))))
r = pd.DataFrame(out)
r.round(3).to_csv(ROOT / "output" / "tables" / "mde_preperiod.csv", index=False)
pd.set_option("display.width", 200)
print(r.round(2).to_string(index=False))
