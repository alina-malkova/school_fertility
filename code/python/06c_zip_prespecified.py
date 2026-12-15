"""Stage 1b Florida ZIP design: pre-specified tests, run once.
Plan LOCKED 2026-12-14: notes/stage1b_plan_florida_zip_LOCKED_2026-12-14.md (§3-5, §11).

Main: log births_zt = a_z + d_{county x t} + sum_t th_t X_z 1[t] + S_z-interactions + e, 2010-2025.
  Sample: ZCTAs with county match, K-12 >= 200 (ACS 2018-22), mean births 2015-19 >= 25.
  S = ACS 2018-22 K-12 private share (pp); X = ACS 2017-21 ln med income, BA+, ln density.
  WLS weights women 15-44 (ACS 2018-22). Cluster by county (67): CR1, t(66); wild cluster bootstrap
  (WCR, Rademacher, null imposed, seed 20261214; 9,999 draws main, 4,999 secondary); ZCTA-cluster secondary.
Tests: (1) first stage = county result (no ZCTA first stage); (2) pre-trends: joint Wald 2010-2021 (ref 2022)
  + linear trend 2010-2022, fail if either wild p < 0.10; (3) 2023; (4) post 2024-25.
Secondary (§11.4): S1 = log higher-order births, S2 = log first births; same gate; Holm across {S1,S2}.
Reported per 10 pp of S, x100 log points.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
import scipy.linalg as sl
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
C, OUT = ROOT / "data" / "clean", ROOT / "output"
SEED, B_MAIN, B_SEC = 20261214, 9999, 4999
covs = ["ln_medinc_1721", "ba_plus_1721", "ln_density_1721"]

b = pd.read_csv(C / "fl_births_zip_year.csv", dtype={"zip": str})
b = b[b.year.between(2010, 2025)]
z = pd.read_csv(C / "fl_zcta_exposure.csv", dtype={"zcta": str}).set_index("zcta")
mean_pre = b[b.year.between(2015, 2019)].groupby("zip").births.mean()
keep = z[(z.k12_total >= 200) & z.fips.notna()].index.intersection(mean_pre[mean_pre >= 25].index)
full = pd.MultiIndex.from_product([sorted(keep), range(2010, 2026)], names=["zip", "year"])
base = b.set_index(["zip", "year"]).reindex(full).fillna(0).reset_index()
base["fips"] = z.fips.reindex(base.zip).values.astype(int)
print(f"sample: {len(keep)} ZCTAs in {base.fips.nunique()} counties, years 2010-2025")


class Design:
    def __init__(self, df, ycol, xfn, cl="fips"):
        df = df[df[ycol] > 0].sort_values(["zip", "year"]).reset_index(drop=True)
        self.dropped = len(full) - len(df)
        self.df = df
        self.g = df[cl].values
        self.G = np.unique(self.g)
        self.sw = np.sqrt(z.women1544.reindex(df.zip).values / z.women1544.reindex(df.zip).values.mean())
        Z = [pd.get_dummies(df.zip).values.astype(float),
             pd.get_dummies(df.fips.astype(str) + "_" + df.year.astype(str)).values.astype(float)]
        for t in range(2011, 2026):
            D = (df.year == t).values.astype(float)
            Z.append(np.column_stack([D * z[v].reindex(df.zip).values for v in covs]))
        # QR with column pivoting: unpivoted QR mis-handles the collinear zip + county x year dummies (bug fixed 2026-12-14)
        Q, R, _ = sl.qr(np.column_stack(Z) * self.sw[:, None], mode="economic", pivoting=True)
        k = np.abs(np.diag(R)) > 1e-10 * np.abs(R[0, 0])
        self.Q, self.kz = Q[:, k], int(k.sum())
        self.yt = self.res(np.log(df[ycol].values) * self.sw)
        self.names, X = xfn(df, z.priv_share.reindex(df.zip).values)
        self.Xt = self.res(X * self.sw[:, None])
        n, kk = self.Xt.shape[0], self.Xt.shape[1] + self.kz
        self.adj = len(self.G) / (len(self.G) - 1) * (n - 1) / (n - kk)

    def res(self, A):
        return A - self.Q @ (self.Q.T @ A)

    def fit(self):
        bread = np.linalg.inv(self.Xt.T @ self.Xt)
        beta = bread @ self.Xt.T @ self.yt
        u = self.yt - self.Xt @ beta
        meat = sum(np.outer(s, s) for s in (self.Xt[self.g == f].T @ u[self.g == f] for f in self.G))
        return beta, bread @ meat @ bread * self.adj

    def wild(self, J, B, rng, chunk=500):
        J = np.atleast_1d(J)
        beta, V = self.fit()
        stat = float(beta[J] @ np.linalg.solve(V[np.ix_(J, J)], beta[J]))
        notJ = [j for j in range(self.Xt.shape[1]) if j not in J]
        Xr = self.Xt[:, notJ]
        br = np.linalg.lstsq(Xr, self.yt, rcond=None)[0] if notJ else np.zeros(0)
        fr = Xr @ br if notJ else np.zeros_like(self.yt)
        ur = self.yt - fr
        gi = np.searchsorted(self.G, self.g)
        bread = np.linalg.inv(self.Xt.T @ self.Xt)
        idx = [np.where(self.g == f)[0] for f in self.G]
        out = []
        for s0 in range(0, B, chunk):
            m = min(chunk, B - s0)
            v = rng.choice([-1.0, 1.0], size=(len(self.G), m))[gi]
            Ys = fr[:, None] + ur[:, None] * v
            Bs = bread @ self.Xt.T @ Ys
            Us = Ys - self.Xt @ Bs
            c = np.stack([bread[J] @ (self.Xt[i].T @ Us[i]) for i in idx])       # G x q x m
            Vs = np.einsum("gib,gjb->bij", c, c) * self.adj
            bs = Bs[J].T
            out.append(np.einsum("bi,bi->b", bs, np.linalg.solve(Vs, bs[..., None])[..., 0]))
        return stat, float(np.mean(np.concatenate(out) >= stat))


def pooled(df, s):
    return ["S_x_2023", "S_x_post"], np.column_stack([(df.year == 2023).values * s, df.year.isin([2024, 2025]).values * s])


def es(df, s):
    ks = [k for k in range(2010, 2026) if k != 2022]
    return [f"S_x_{k}" for k in ks], np.column_stack([(df.year == k).values * s for k in ks])


def trend(df, s):
    pre = (df.year <= 2022).values
    return ["S_x_trend", "S_x_2023", "S_x_post"], np.column_stack(
        [pre * (df.year.values - 2022) * s, (df.year == 2023).values * s, df.year.isin([2024, 2025]).values * s])


tdf = stats.t(66)
fmt = lambda bb, se: f"{1000*bb:6.2f} ({1000*se:4.2f})"


def run(ycol, label, B, rng):
    print("\n" + "=" * 92 + f"\n{label}: outcome log {ycol}, per 10 pp ZCTA private share (x100 log points)\n" + "=" * 92)
    E = Design(base, ycol, es)
    print(f"ZCTA-years: {len(E.df)}; set aside (zero births in outcome): {E.dropped}")
    b_es, V_es = E.fit()
    pre = [i for i, n in enumerate(E.names) if int(n[-4:]) <= 2021]
    W, p_joint = E.wild(pre, B, rng)
    pF = 1 - stats.f(len(pre), 66).cdf(W / len(pre))
    T = Design(base, ycol, trend)
    b_tr, V_tr = T.fit()
    _, p_tr = T.wild([0], B, rng)
    print(f"(2) Pre-trends: joint F(12,66) = {W/len(pre):.2f}, p(F) = {pF:.3f}, p(wild) = {p_joint:.3f}")
    print(f"    linear pre-trend 2010-2022: {fmt(b_tr[0], np.sqrt(V_tr[0,0]))} per year, "
          f"p(t66) = {2*tdf.sf(abs(b_tr[0]/np.sqrt(V_tr[0,0]))):.3f}, p(wild) = {p_tr:.3f}")
    fail = p_joint < .10 or p_tr < .10
    print(f"    -> pre-trend gate: {'FAIL' if fail else 'PASS'}")
    P = Design(base, ycol, pooled)
    bb, V = P.fit()
    se = np.sqrt(np.diag(V))
    _, p23 = P.wild([0], B, rng)
    _, pp = P.wild([1], B, rng)
    Pz = Design(base, ycol, pooled, cl="zip")
    _, Vz = Pz.fit()
    ci = bb[1] + np.array([-1, 1]) * tdf.ppf(.975) * se[1]
    print(f"(3) 2023: {fmt(bb[0], se[0])}, p(t66) = {2*tdf.sf(abs(bb[0]/se[0])):.3f}, p(wild) = {p23:.3f}")
    print(f"(4) post 2024-25: {fmt(bb[1], se[1])}, 95% CI [{1000*ci[0]:.2f}, {1000*ci[1]:.2f}], "
          f"p(t66) = {2*tdf.sf(abs(bb[1]/se[1])):.3f}, p(wild) = {pp:.3f}; ZCTA-clustered SE {1000*np.sqrt(Vz[1,1]):.2f}")
    est = pd.DataFrame({"year": [int(n[-4:]) for n in E.names], "b": 1000 * b_es, "se": 1000 * np.sqrt(np.diag(V_es))})
    est = pd.concat([est, pd.DataFrame({"year": [2022], "b": [0.0], "se": [0.0]})]).sort_values("year")
    est["outcome"] = ycol
    return dict(outcome=ycol, n_zcta=E.df.zip.nunique(), n_obs=len(P.df), set_aside=P.dropped,
                joint_F=W / len(pre), p_joint_F=pF, p_joint_wild=p_joint, trend=1000 * b_tr[0],
                p_trend_wild=p_tr, gate="FAIL" if fail else "PASS", b_2023=1000 * bb[0], se_2023=1000 * se[0],
                p_2023_wild=p23, b_post=1000 * bb[1], se_post=1000 * se[1], ci_lo=1000 * ci[0], ci_hi=1000 * ci[1],
                p_post_t66=2 * tdf.sf(abs(bb[1] / se[1])), p_post_wild=pp, se_post_zcta=1000 * np.sqrt(Vz[1, 1])), est


rng = np.random.default_rng(SEED)
print("(1) First stage: none at ZCTA level (scholarships by county only). County first stage (05a): "
      "+2.15 per 100 K-12 children per 10 pp, t = 3.59 -> PASS at county level. Known limitation.")
rows, ests = [], []
r, e = run("births", "MAIN", B_MAIN, rng); rows.append(r); ests.append(e)
for y, lab in [("births_higher", "SECONDARY S1 (higher-order births)"), ("births_first", "SECONDARY S2 (first births)")]:
    r, e = run(y, lab, B_SEC, rng); rows.append(r); ests.append(e)
# Holm across S1, S2 (wild p)
sec = sorted(rows[1:], key=lambda d: d["p_post_wild"])
m = len(sec); run_max = 0
for i, d in enumerate(sec):
    run_max = max(run_max, min(1, (m - i) * d["p_post_wild"]))
    d["p_post_holm"] = run_max
print("\nHolm-adjusted post p (wild) across S1/S2: " + ", ".join(f"{d['outcome']}: {d['p_post_holm']:.3f}" for d in sec))
res = pd.DataFrame(rows)
res.round(4).to_csv(OUT / "tables" / "stage1b_zip_prespecified.csv", index=False)
est = pd.concat(ests)
est.round(3).to_csv(OUT / "tables" / "stage1b_zip_event_study.csv", index=False)

fig, axes = plt.subplots(1, 3, figsize=(15, 4.2), sharey=True)
for ax, (y, lab) in zip(axes, [("births", "all births (main)"), ("births_higher", "higher-order (S1)"), ("births_first", "first births (S2)")]):
    t_ = est[est.outcome == y]
    ax.errorbar(t_.year, t_.b, yerr=tdf.ppf(.975) * t_.se, fmt="o", capsize=3)
    ax.axhline(0, color="k", lw=.6); ax.axvline(2022.5, color="C3", ls="--", lw=.8)
    ax.axvspan(2023.5, 2025.5, color="C3", alpha=.07); ax.set_title(lab); ax.set_xlabel("year of birth")
axes[0].set_ylabel("log births x100 per 10 pp private share")
fig.suptitle("Florida HB 1, ZCTA design with county x year FE (ref. 2022), 95% CI t(66), county-clustered")
fig.tight_layout(); fig.savefig(OUT / "figures" / "stage1b_zip_event_study.png", dpi=150)
pd.set_option("display.width", 250)
print("\n" + res.round(3).T.to_string())
