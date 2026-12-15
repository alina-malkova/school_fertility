"""Stage 1b ZIP design: MDE using ONLY 2010-2019 births (plan notes/stage1b_plan_florida_zip.md §7;
author approval 2026-12-14 "do b"). Births are cut to <= 2019 at load.

Main spec (draft plan §4): log births_zt = a_z + d_{county x t} + sum_t th_t X_z 1[t]
   + b_ant S_z 1[t=T] + b S_z 1[t in T+1..T+2] + e;  weights women 15-44 (ACS 2018-22);
   sample: ZCTAs with K-12 >= 200 and mean births 2015-19 >= 25 (draft thresholds).
Placebo T = 2015, 2016, 2017.  MDE = (t.975 + t.80, df 66) x county-clustered SE; and x SD of b over
1,000 permutations of S_z WITHIN county.  Also: without covariates; ZCTA-clustered SE.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
import scipy.linalg as sl

ROOT = Path(__file__).resolve().parents[2]
C, OUT = ROOT / "data" / "clean", ROOT / "output"
b = pd.read_csv(C / "fl_births_zip_year.csv", dtype={"zip": str})
b = b[(b.year >= 2010) & (b.year <= 2019)]                                   # <-- hard truncation
assert b.year.max() <= 2019
z = pd.read_csv(C / "fl_zcta_exposure.csv", dtype={"zcta": str}).set_index("zcta")
covs = ["ln_medinc_1721", "ba_plus_1721", "ln_density_1721"]

mean_pre = b[b.year.between(2015, 2019)].groupby("zip").births.mean()
keep = z[(z.k12_total >= 200) & z.fips.notna()].index.intersection(mean_pre[mean_pre >= 25].index)
d = b[b.zip.isin(keep)].copy()
full = pd.MultiIndex.from_product([keep, range(2010, 2020)], names=["zip", "year"])
d = d.set_index(["zip", "year"]).reindex(full).reset_index()
print(f"sample ZCTAs: {len(keep)} | zero/missing ZCTA-years set aside: {d.births.isna().sum() + (d.births == 0).sum()}")
d = d[d.births > 0]
d["fips"] = z.fips.reindex(d.zip).values
d["S"] = z.priv_share.reindex(d.zip).values
d["w"] = z.women1544.reindex(d.zip).values
d["y"] = np.log(d.births)


def design(df, T, with_cov):
    df = df[df.year <= T + 2].reset_index(drop=True)
    sw = np.sqrt(df.w / df.w.mean()).values
    Z = [pd.get_dummies(df.zip).values.astype(float),
         pd.get_dummies(df.fips.astype(int).astype(str) + "_" + df.year.astype(str)).values.astype(float)]
    if with_cov:
        for t in sorted(df.year.unique())[1:]:
            D = (df.year == t).values.astype(float)
            Z.append(np.column_stack([D * z[v].reindex(df.zip).values for v in covs]))
    Zw = np.column_stack(Z) * sw[:, None]
    # QR with column pivoting: unpivoted QR mis-handles the collinear zip + county x year dummies (bug fixed 2026-12-14)
    Q, R, _ = sl.qr(Zw, mode="economic", pivoting=True)
    Q = Q[:, np.abs(np.diag(R)) > 1e-10 * np.abs(R[0, 0])]
    res = lambda A: A - Q @ (Q.T @ A)
    return df, sw, Q.shape[1], res


def cols(df, s, T):
    return np.column_stack([(df.year == T).values * s, df.year.between(T + 1, T + 2).values * s])


def est(df, sw, kz, res, s, T, cl):
    X = res(cols(df, s, T) * sw[:, None]); y = res(df.y.values * sw)
    bread = np.linalg.inv(X.T @ X); beta = bread @ X.T @ y; u = y - X @ beta
    g = df[cl].values; G = np.unique(g)
    meat = sum(np.outer(X[g == h].T @ u[g == h], X[g == h].T @ u[g == h]) for h in G)
    n, k = len(y), X.shape[1] + kz
    V = bread @ meat @ bread * len(G) / (len(G) - 1) * (n - 1) / (n - k)
    return beta, V, X, y


rng = np.random.default_rng(20261214)
mult66 = stats.t.ppf(.975, 66) + stats.t.ppf(.80, 66)
rows = []
for with_cov in [True, False]:
    for T in [2015, 2016, 2017]:
        df, sw, kz, res = design(d, T, with_cov)
        beta, V, X, y = est(df, sw, kz, res, df.S.values, T, "fips")
        _, Vz, _, _ = est(df, sw, kz, res, df.S.values, T, "zip")
        perm = []
        Sz = z.priv_share.reindex(keep)
        cz = z.fips.reindex(keep)
        for _ in range(1000):
            Sp = Sz.groupby(cz).transform(lambda s: pd.Series(rng.permutation(s.values), index=s.index))
            Xp = res(cols(df, Sp.reindex(df.zip).values, T) * sw[:, None])
            perm.append(np.linalg.lstsq(Xp, y, rcond=None)[0][1])
        se, sez, sdp = np.sqrt(V[1, 1]), np.sqrt(Vz[1, 1]), np.std(perm, ddof=1)
        rows.append(dict(covariates=with_cov, placebo_T=T, n_zcta=df.zip.nunique(), n_obs=len(df),
                         placebo_b_pct_per10pp=1000 * beta[1], se_county_pct_per10pp=1000 * se,
                         mde_county_pct_per10pp=1000 * mult66 * se, se_zcta_pct_per10pp=1000 * sez,
                         mde_perm_within_county_pct_per10pp=1000 * mult66 * sdp,
                         placebo_p_perm=float(np.mean(np.abs(perm) >= abs(beta[1])))))
        print(rows[-1])
r = pd.DataFrame(rows)
r.round(3).to_csv(OUT / "tables" / "zip_mde_preperiod.csv", index=False)
pd.set_option("display.width", 250)
print(r.round(2).to_string(index=False))
