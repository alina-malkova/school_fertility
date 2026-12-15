"""Stage 1b ZIP design: robustness rows (plan LOCKED 2026-12-14 §6), run after the pre-specified tests (06c).
Pooled post 2024-25 coefficient (and 2023), per 10 pp, x100 log points. County-clustered CR1, t(66);
wild cluster bootstrap (WCR, Rademacher, null imposed) with 4,999 draws (§11.5) for OLS rows; PPML: t(66) only.
Rows (main outcome, as pre-specified):
  PPML on births, all matched ZCTAs (K-12 >= 200), no births threshold, zeros kept
  births threshold 10 / 50;  K-12 threshold 100 / 500;  unweighted;  no covariates;
  exposure shrunk to county mean (empirical Bayes with ACS SE);  ZCTA clustering;  drop Miami-Dade.
The same rows for S1 (higher-order births) are run as well and are labelled EXPLORATORY (not in §6).
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
import scipy.linalg as sl

ROOT = Path(__file__).resolve().parents[2]
C, OUT = ROOT / "data" / "clean", ROOT / "output"
SEED, B = 20261214, 4999
covs = ["ln_medinc_1721", "ba_plus_1721", "ln_density_1721"]
tdf = stats.t(66)

b = pd.read_csv(C / "fl_births_zip_year.csv", dtype={"zip": str})
b = b[b.year.between(2010, 2025)]
z = pd.read_csv(C / "fl_zcta_exposure.csv", dtype={"zcta": str}).set_index("zcta")
z = z[z.fips.notna() & z.priv_share.notna() & z[covs].notna().all(axis=1)].copy()
z["fips"] = z.fips.astype(int)
mean_pre = b[b.year.between(2015, 2019)].groupby("zip").births.mean()


def eb_exposure(keep):
    """Shrink S toward the (unweighted) county mean of the sample: lam = tau2 / (tau2 + se^2)."""
    s = z.loc[keep, ["priv_share", "priv_share_se", "fips"]]
    m = s.groupby("fips").priv_share.transform("mean")
    dev = s.priv_share - m
    tau2 = max(dev.var() - (s.priv_share_se ** 2).mean(), 1e-6)
    lam = tau2 / (tau2 + s.priv_share_se ** 2)
    print(f"   EB: within-county var {dev.var():.1f}, mean se^2 {(s.priv_share_se**2).mean():.1f}, "
          f"tau2 {tau2:.1f}, median lambda {lam.median():.2f}")
    return m + lam * dev


def panel(k12=200, bmin=25):
    keep = z[z.k12_total >= k12].index
    if bmin is not None:
        keep = keep.intersection(mean_pre[mean_pre >= bmin].index)
    else:
        keep = keep.intersection(mean_pre.index)
    full = pd.MultiIndex.from_product([sorted(keep), range(2010, 2026)], names=["zip", "year"])
    d = b.set_index(["zip", "year"]).reindex(full).fillna(0).reset_index()
    d["fips"] = z.fips.reindex(d.zip).values
    return d, keep


def fe_matrix(df, use_covs):
    Z = [pd.get_dummies(df.zip).values.astype(float),
         pd.get_dummies(df.fips.astype(str) + "_" + df.year.astype(str)).values.astype(float)]
    if use_covs:
        for t in range(2011, 2026):
            D = (df.year == t).values.astype(float)
            Z.append(np.column_stack([D * z[v].reindex(df.zip).values for v in covs]))
    return np.column_stack(Z)


def xcols(df, s):
    return np.column_stack([(df.year == 2023).values * s, df.year.isin([2024, 2025]).values * s])


def partial(Zw, A):
    # QR with column pivoting: unpivoted QR mis-handles the collinear zip + county x year dummies (bug fixed 2026-12-14)
    Q, R, _ = sl.qr(Zw, mode="economic", pivoting=True)
    Q = Q[:, np.abs(np.diag(R)) > 1e-10 * np.abs(R[0, 0])]
    return A - Q @ (Q.T @ A), Q.shape[1]


def crv(Xt, ut, g, kz):
    G = np.unique(g)
    bread = np.linalg.inv(Xt.T @ Xt)
    meat = sum(np.outer(s, s) for s in (Xt[g == f].T @ ut[g == f] for f in G))
    n, k = len(ut), Xt.shape[1] + kz
    return bread @ meat @ bread * len(G) / (len(G) - 1) * (n - 1) / (n - k)


def wild_p(Xt, yt, g, kz, j, rng, chunk=500):
    G = np.unique(g); gi = np.searchsorted(G, g); idx = [np.where(g == f)[0] for f in G]
    bread = np.linalg.inv(Xt.T @ Xt)
    beta = bread @ Xt.T @ yt
    V = crv(Xt, yt - Xt @ beta, g, kz)
    t0 = abs(beta[j] / np.sqrt(V[j, j]))
    o = [i for i in range(Xt.shape[1]) if i != j]
    br = np.linalg.lstsq(Xt[:, o], yt, rcond=None)[0]
    fr = Xt[:, o] @ br; ur = yt - fr
    n, k = len(yt), Xt.shape[1] + kz
    adj = len(G) / (len(G) - 1) * (n - 1) / (n - k)
    ts = []
    for s0 in range(0, B, chunk):
        m = min(chunk, B - s0)
        v = rng.choice([-1.0, 1.0], size=(len(G), m))[gi]
        Ys = fr[:, None] + ur[:, None] * v
        Bs = bread @ Xt.T @ Ys
        Us = Ys - Xt @ Bs
        c = np.stack([bread[j] @ (Xt[i].T @ Us[i]) for i in idx])          # G x m
        ts.append(np.abs(Bs[j] / np.sqrt((c ** 2).sum(0) * adj)))
    return float(np.mean(np.concatenate(ts) >= t0))


def ols_row(label, ycol, rng, k12=200, bmin=25, weights=True, use_covs=True, eb=False, cl="fips", drop=None):
    d, keep = panel(k12, bmin)
    if drop is not None:
        d = d[d.fips != drop]
    d = d[d[ycol] > 0].sort_values(["zip", "year"]).reset_index(drop=True)
    S = eb_exposure(keep) if eb else z.priv_share
    w = z.women1544.reindex(d.zip).values.astype(float) if weights else np.ones(len(d))
    sw = np.sqrt(w / w.mean())
    Zw = fe_matrix(d, use_covs) * sw[:, None]
    X = xcols(d, S.reindex(d.zip).values) * sw[:, None]
    y = np.log(d[ycol].values) * sw
    A, kz = partial(Zw, np.column_stack([y, X]))
    yt, Xt = A[:, 0], A[:, 1:]
    beta = np.linalg.lstsq(Xt, yt, rcond=None)[0]
    g = d[cl].values
    V = crv(Xt, yt - Xt @ beta, g, kz)
    se = np.sqrt(np.diag(V))
    G = len(np.unique(g))
    td = stats.t(G - 1)
    p_w = wild_p(Xt, yt, g, kz, 1, rng)
    return dict(outcome=ycol, spec=label, model="OLS log", n_zcta=d.zip.nunique(), n_obs=len(d), clusters=G,
                b_2023=1000 * beta[0], se_2023=1000 * se[0], b_post=1000 * beta[1], se_post=1000 * se[1],
                ci_lo=1000 * (beta[1] - td.ppf(.975) * se[1]), ci_hi=1000 * (beta[1] + td.ppf(.975) * se[1]),
                p_post_t=2 * td.sf(abs(beta[1] / se[1])), p_post_wild=p_w)


def ppml_row(label, ycol, k12=200):
    d, keep = panel(k12, None)
    tot = d.groupby("zip")[ycol].transform("sum")
    d = d[tot > 0].sort_values(["zip", "year"]).reset_index(drop=True)
    y = d[ycol].values.astype(float)
    w = z.women1544.reindex(d.zip).values.astype(float); w = w / w.mean()
    Z = fe_matrix(d, True)
    X = xcols(d, z.priv_share.reindex(d.zip).values)
    # IRLS for weighted Poisson with FE (FWL inside each iteration)
    mu = (y + y.mean()) / 2
    eta = np.log(mu)
    for it in range(100):
        zt = eta + (y - mu) / mu
        sw = np.sqrt(w * mu)
        A, kz = partial(Z * sw[:, None], np.column_stack([zt * sw, X * sw[:, None]]))
        beta = np.linalg.lstsq(A[:, 1:], A[:, 0], rcond=None)[0]
        resid = A[:, 0] - A[:, 1:] @ beta                   # = sw * (zt - eta_new)
        eta_new = zt - resid / sw
        dev = np.max(np.abs(eta_new - eta))
        eta = eta_new; mu = np.exp(eta)
        if dev < 1e-9:
            break
    sw = np.sqrt(w * mu)
    A, kz = partial(Z * sw[:, None], X * sw[:, None])
    ut = np.sqrt(w) * (y - mu) / np.sqrt(mu)
    V = crv(A, ut, d.fips.values, kz)
    se = np.sqrt(np.diag(V))
    print(f"   PPML converged in {it+1} iterations (max change {dev:.1e}); zeros: {(y==0).sum()}")
    return dict(outcome=ycol, spec=label, model="PPML", n_zcta=d.zip.nunique(), n_obs=len(d), clusters=67,
                b_2023=1000 * beta[0], se_2023=1000 * se[0], b_post=1000 * beta[1], se_post=1000 * se[1],
                ci_lo=1000 * (beta[1] - tdf.ppf(.975) * se[1]), ci_hi=1000 * (beta[1] + tdf.ppf(.975) * se[1]),
                p_post_t=2 * tdf.sf(abs(beta[1] / se[1])), p_post_wild=np.nan)


rng = np.random.default_rng(SEED)
rows = []
for ycol in ["births", "births_higher"]:
    print(f"\n=== outcome {ycol} ===")
    specs = [("main spec (reproduces 06c)", {}),
             ("births threshold 10", dict(bmin=10)), ("births threshold 50", dict(bmin=50)),
             ("K-12 threshold 100", dict(k12=100)), ("K-12 threshold 500", dict(k12=500)),
             ("unweighted", dict(weights=False)), ("no covariates", dict(use_covs=False)),
             ("EB-shrunk exposure", dict(eb=True)), ("ZCTA clustering", dict(cl="zip")),
             ("drop Miami-Dade", dict(drop=12086))]
    for lab, kw in specs:
        r = ols_row(lab, ycol, rng, **kw)
        rows.append(r)
        print(f"{lab:30s} post {r['b_post']:6.2f} ({r['se_post']:4.2f}) [{r['ci_lo']:6.2f},{r['ci_hi']:6.2f}] "
              f"p_t {r['p_post_t']:.3f} p_wild {r['p_post_wild']:.3f} | 2023 {r['b_2023']:5.2f} | n_zcta {r['n_zcta']}")
    r = ppml_row("PPML, no births threshold", ycol)
    rows.append(r)
    print(f"{'PPML, no births threshold':30s} post {r['b_post']:6.2f} ({r['se_post']:4.2f}) "
          f"[{r['ci_lo']:6.2f},{r['ci_hi']:6.2f}] p_t {r['p_post_t']:.3f} | 2023 {r['b_2023']:5.2f} | n_zcta {r['n_zcta']}")
res = pd.DataFrame(rows)
res["status"] = np.where(res.outcome == "births", "pre-specified (§6)", "EXPLORATORY (S1, not in §6)")
res.round(4).to_csv(OUT / "tables" / "stage1b_zip_robustness.csv", index=False)
pd.set_option("display.width", 250)
print("\n" + res[["outcome", "spec", "n_zcta", "b_post", "se_post", "ci_lo", "ci_hi", "p_post_t", "p_post_wild", "b_2023"]]
      .round(2).to_string(index=False))
