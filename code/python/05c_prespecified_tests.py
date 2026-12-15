"""Stage 1 Florida, pre-specified tests (plan LOCKED 2026-12-14: notes/stage1_plan_florida_LOCKED_2026-12-14.md).
Run once. Order: (1) first stage [done in 05a, re-reported], (2) pre-trends, (3) 2023 anticipation, (4) main.

Main spec: log GFR_ct = a_c + l_t + sum_t th_t (X_c x 1[year=t]) + S_c-interactions + e
  sample 67 counties x 2010-2025; GFR = 1000 births / women1544 (main denominator, option b)
  S = ACS 2018-22 K-12 private share (pp); X = ln med income, BA+, ln density (ACS 2015-19)
  WLS weights = women 15-44 in 2019; county-clustered CR1, t(66); wild cluster bootstrap (WCR,
  Rademacher, null imposed, 9,999 draws, seed 20261214); randomization inference (5,000 permutations of S).
Estimates reported per 10 pp of S, in log points x 100 (~%).
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
C, OUT = ROOT / "data" / "clean", ROOT / "output"
SEED, B_MAIN, B_ROB, R_RI = 20261214, 9999, 1999, 5000

births = pd.read_csv(C / "fl_births_county_year.csv")
women = pd.read_csv(C / "fl_women1544_county_year.csv")
expo = pd.read_csv(C / "fl_exposure_county.csv").set_index("fips")
cov = pd.read_csv(C / "fl_covariates_county.csv").set_index("fips")
panel0 = births.merge(women[["fips", "year", "women1544", "women1544_alt_seer"]], on=["fips", "year"])
wt19 = women[women.year == 2019].set_index("fips").women1544


class Design:
    """FWL: partial county FE, year FE, year x covariates out of y and the S-columns (weighted)."""

    def __init__(self, df, S, xcols_fn, covs=True, weights=True, denom="women1544"):
        self.df = df = df.sort_values(["fips", "year"]).reset_index(drop=True)
        self.g = df.fips.values
        self.G = np.unique(self.g)
        W = wt19.reindex(df.fips).values.astype(float) if weights else np.ones(len(df))
        self.sw = np.sqrt(W / W.mean())
        y = np.log(1000 * df.births / df[denom]).values
        yrs = sorted(df.year.unique())
        Z = [(self.g == f).astype(float) for f in self.G]
        for t in yrs[1:]:
            D = (df.year == t).astype(float).values
            Z.append(D)
            if covs:
                Z += [D * cov[v].reindex(df.fips).values for v in cov.columns]
        Zw = np.column_stack(Z) * self.sw[:, None]
        Q, R = np.linalg.qr(Zw)
        keep = np.abs(np.diag(R)) > 1e-9
        self.Q = Q[:, keep]
        self.kz = keep.sum()
        self.xcols_fn = xcols_fn
        self.yt = self.resid(y * self.sw)
        self.S = S
        self.names, X = xcols_fn(df, S.reindex(df.fips).values)
        self.Xt = self.resid(X * self.sw[:, None])

    def resid(self, A):
        return A - self.Q @ (self.Q.T @ A)

    def Xt_for(self, Svals):
        _, X = self.xcols_fn(self.df, Svals)
        return self.resid(X * self.sw[:, None])

    def fit(self, Xt=None, yt=None):
        Xt = self.Xt if Xt is None else Xt
        yt = self.yt if yt is None else yt
        bread = np.linalg.inv(Xt.T @ Xt)
        beta = bread @ Xt.T @ yt
        u = yt - Xt @ beta
        n, k = Xt.shape[0], Xt.shape[1] + self.kz
        adj = len(self.G) / (len(self.G) - 1) * (n - 1) / (n - k)
        meat = np.zeros((Xt.shape[1],) * 2)
        for f in self.G:
            i = self.g == f
            s = Xt[i].T @ u[i]
            meat += np.outer(s, s)
        return beta, bread @ meat @ bread * adj

    def wild(self, J, B, rng):
        """WCR bootstrap, H0: beta_J = 0. Returns (stat, p). t-stat if |J|==1 else Wald."""
        J = np.atleast_1d(J)
        beta, V = self.fit()
        bJ, VJ = beta[J], V[np.ix_(J, J)]
        stat = float(bJ @ np.linalg.solve(VJ, bJ))
        notJ = [j for j in range(self.Xt.shape[1]) if j not in J]
        Xr = self.Xt[:, notJ]
        br = np.linalg.lstsq(Xr, self.yt, rcond=None)[0]
        fr, ur = Xr @ br, self.yt - Xr @ br
        gi = np.searchsorted(self.G, self.g)
        v = rng.choice([-1.0, 1.0], size=(len(self.G), B))[gi]          # n x B
        Ys = fr[:, None] + ur[:, None] * v
        bread = np.linalg.inv(self.Xt.T @ self.Xt)
        Bs = bread @ self.Xt.T @ Ys                                      # k x B
        Us = Ys - self.Xt @ Bs
        n, k = self.Xt.shape[0], self.Xt.shape[1] + self.kz
        adj = len(self.G) / (len(self.G) - 1) * (n - 1) / (n - k)
        BJ = bread[J]                                                    # q x k
        c = np.stack([BJ @ (self.Xt[self.g == f].T @ Us[self.g == f]) for f in self.G])  # G x q x B
        Vs = np.einsum("gib,gjb->bij", c, c) * adj                       # B x q x q
        bs = Bs[J].T                                                     # B x q
        stats_b = np.einsum("bi,bi->b", bs, np.linalg.solve(Vs, bs[..., None])[..., 0])
        return stat, float(np.mean(stats_b >= stat))

    def ri(self, j, R, rng):
        beta, _ = self.fit()
        Sv = self.S.values
        draws = np.empty(R)
        for r in range(R):
            Sp = pd.Series(rng.permutation(Sv), index=self.S.index).reindex(self.df.fips).values
            Xt = self.Xt_for(Sp)
            draws[r] = np.linalg.lstsq(Xt, self.yt, rcond=None)[0][j]
        return float(np.mean(np.abs(draws) >= abs(beta[j])))


def pooled_cols(df, s):
    return ["S_x_2023", "S_x_post"], np.column_stack(
        [(df.year == 2023).values * s, df.year.isin([2024, 2025]).values * s])


def es_cols(df, s):
    ks = [k for k in sorted(df.year.unique()) if k != 2022]
    return [f"S_x_{k}" for k in ks], np.column_stack([(df.year == k).values * s for k in ks])


def trend_cols(df, s):
    pre = (df.year <= 2022).values
    return ["S_x_pretrend", "S_x_2023", "S_x_post"], np.column_stack(
        [pre * (df.year.values - 2022) * s, (df.year == 2023).values * s, df.year.isin([2024, 2025]).values * s])


tdf = stats.t(66)
fmt = lambda b, se: f"{1000*b:7.2f} ({1000*se:5.2f})"
results = []
rng = np.random.default_rng(SEED)
S_main = expo.priv_acs
P = panel0[(panel0.year >= 2010) & (panel0.year <= 2025)]

print("=" * 90, "\nPRE-SPECIFIED TESTS (main spec), per 10 pp ACS private share, x100 log points\n" + "=" * 90)
fs = pd.read_csv(OUT / "tables" / "first_stage.csv")
f1 = fs[(fs.exposure == "priv_acs") & (fs.outcome == "d_stepup_2325") & (fs.weights == "weighted")].iloc[0]
print(f"(1) First stage [05a]: Step Up headcount change per 100 K-12 children = {f1.b_per_10pp:.2f} per 10 pp, "
      f"t = {f1.t:.2f}  -> {'PASS' if f1.t >= 2 and f1.b_per_10pp > 0 else 'FAIL'}")

es = Design(P, S_main, es_cols)
b_es, V_es = es.fit()
pre_idx = [i for i, n in enumerate(es.names) if int(n[-4:]) <= 2021]
W_pre, p_pre_wild = es.wild(pre_idx, B_MAIN, rng)
q = len(pre_idx)
p_pre_F = 1 - stats.f(q, 66).cdf(W_pre / q)
tr = Design(P, S_main, trend_cols)
b_tr, V_tr = tr.fit()
t_tr, p_tr_wild = tr.wild([0], B_MAIN, rng)
p_tr = 2 * tdf.sf(abs(b_tr[0] / np.sqrt(V_tr[0, 0])))
print(f"(2) Pre-trends: joint Wald (12 pre coefs 2010-2021) F = {W_pre/q:.2f}, p(F(12,66)) = {p_pre_F:.3f}, "
      f"p(wild) = {p_pre_wild:.3f}")
print(f"    Linear pre-trend in S x (t-2022), 2010-2022: {fmt(b_tr[0], np.sqrt(V_tr[0,0]))} per year, "
      f"p(t66) = {p_tr:.3f}, p(wild) = {p_tr_wild:.3f}")
pre_fail = (p_pre_wild < 0.10) or (p_tr_wild < 0.10)
print(f"    -> pre-trend gate: {'FAIL' if pre_fail else 'PASS'} (rule: fail if joint p < 0.10 or linear-trend p < 0.10)")

pm = Design(P, S_main, pooled_cols)
b, V = pm.fit()
se = np.sqrt(np.diag(V))
_, p_ant_wild = pm.wild([0], B_MAIN, rng)
_, p_main_wild = pm.wild([1], B_MAIN, rng)
p_ant_ri = pm.ri(0, R_RI, rng)
p_main_ri = pm.ri(1, R_RI, rng)
ci = (b[1] - tdf.ppf(.975) * se[1], b[1] + tdf.ppf(.975) * se[1])
print(f"(3) Anticipation 2023: {fmt(b[0], se[0])}, p(t66) = {2*tdf.sf(abs(b[0]/se[0])):.3f}, "
      f"p(wild) = {p_ant_wild:.3f}, p(RI) = {p_ant_ri:.3f}")
print(f"(4) MAIN post 2024-25: {fmt(b[1], se[1])}, 95% CI [{1000*ci[0]:.2f}, {1000*ci[1]:.2f}], "
      f"p(t66) = {2*tdf.sf(abs(b[1]/se[1])):.3f}, p(wild) = {p_main_wild:.3f}, p(RI) = {p_main_ri:.3f}")
gap = S_main.quantile(.9) - S_main.quantile(.1)
print(f"    p10->p90 exposure gap ({gap:.1f} pp): {100*b[1]*gap:.2f}% "
      f"[{100*ci[0]*gap:.2f}, {100*ci[1]*gap:.2f}]")
results.append(dict(spec="MAIN", b_2023=1000*b[0], se_2023=1000*se[0], p_2023_wild=p_ant_wild,
                    b_post=1000*b[1], se_post=1000*se[1], ci_lo=1000*ci[0], ci_hi=1000*ci[1],
                    p_post_t66=2*tdf.sf(abs(b[1]/se[1])), p_post_wild=p_main_wild, p_post_ri=p_main_ri,
                    n_counties=67, years="2010-2025"))

# event-study table + figure
es_tab = pd.DataFrame({"year": [int(n[-4:]) for n in es.names], "b": 1000 * b_es, "se": 1000 * np.sqrt(np.diag(V_es))})
es_tab = pd.concat([es_tab, pd.DataFrame({"year": [2022], "b": [0.0], "se": [0.0]})]).sort_values("year")
es_tab.round(3).to_csv(OUT / "tables" / "stage1_event_study.csv", index=False)
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.errorbar(es_tab.year, es_tab.b, yerr=tdf.ppf(.975) * es_tab.se, fmt="o", capsize=3, color="C0")
ax.axhline(0, color="k", lw=.6); ax.axvline(2022.5, color="C3", ls="--", lw=.8)
ax.axvspan(2023.5, 2025.5, color="C3", alpha=.07)
ax.set(xlabel="year of birth", ylabel="effect on log GFR x100, per 10 pp private share",
       title="Florida HB 1: event study, ACS private-share exposure (ref. 2022), 95% CI t(66)")
fig.tight_layout(); fig.savefig(OUT / "figures" / "stage1_event_study.png", dpi=150)

# ---------------- pre-registered robustness (§7), reported after the tests ----------------
print("\n" + "=" * 90 + "\nROBUSTNESS (plan §7), post coefficient per 10 pp; wild p with 1,999 draws\n" + "=" * 90)
lee_charlotte = [12071, 12015]
rob = [
    ("alt denominator: SEER only (2010-2024)", P[P.year <= 2024], S_main, dict(denom="women1544_alt_seer")),
    ("no year x covariates", P, S_main, dict(covs=False)),
    ("unweighted", P, S_main, dict(weights=False)),
    ("exposure: PSS-based share", P, expo.priv_pss, {}),
    ("drop Sumter", P[P.fips != 12119], S_main.drop(12119), {}),
    ("drop counties < 2,000 women 15-44 (2019)", P[P.fips.isin(wt19[wt19 >= 2000].index)],
     S_main[wt19 >= 2000], {}),
    ("drop Lee", P[P.fips != 12071], S_main.drop(12071), {}),
    ("drop Charlotte", P[P.fips != 12015], S_main.drop(12015), {}),
    ("window 2015-2025", P[P.year >= 2015], S_main, {}),
]
terc = pd.qcut(S_main, 3, labels=False)
hi_lo = terc[terc != 1]
rob.append(("binary: top vs bottom tercile (S in 0/10 so units = per 10 pp)", P[P.fips.isin(hi_lo.index)],
            (hi_lo == 2).astype(float) * 10, {}))
for name, df, S, kw in rob:
    d = Design(df, S, pooled_cols, **kw)
    bb, VV = d.fit()
    ss = np.sqrt(np.diag(VV))
    G = len(d.G)
    tg = stats.t(G - 1)
    _, pw = d.wild([1], B_ROB, rng)
    lo, hi = bb[1] - tg.ppf(.975) * ss[1], bb[1] + tg.ppf(.975) * ss[1]
    print(f"  {name:62s} post {fmt(bb[1], ss[1])}  CI [{1000*lo:6.2f},{1000*hi:6.2f}]  p(wild) {pw:.3f}"
          f"   | 2023 {fmt(bb[0], ss[0])}")
    results.append(dict(spec=name, b_2023=1000*bb[0], se_2023=1000*ss[0], b_post=1000*bb[1], se_post=1000*ss[1],
                        ci_lo=1000*lo, ci_hi=1000*hi, p_post_t66=2*tg.sf(abs(bb[1]/ss[1])), p_post_wild=pw,
                        n_counties=G, years=f"{df.year.min()}-{df.year.max()}"))
print("  NOT RUN (data not built): year x distance to nearest out-of-state abortion provider (§7b); PPML (§7g).")
pd.DataFrame(results).round(4).to_csv(OUT / "tables" / "stage1_prespecified.csv", index=False)
