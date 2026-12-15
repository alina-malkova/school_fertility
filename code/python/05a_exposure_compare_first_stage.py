"""(1) Compare exposure measures ACS vs PSS.  (2) First stage: does exposure predict scholarship growth
after HB 1?  Uses no birth data.  Plan: notes/stage1_plan_florida.md §3 (pre-specified test 1).

Dose outcomes (per 100 K-12 children, ACS 2018-22 K-12 enrolled):
  d_fes_2325 : FES FTE 2024-25 minus FES FTE 2022-23
  d_tot_2325 : FES FTE 2024-25 minus (FES FTE 2022-23 + FTC students June 2023)   [lower bound:
               post-2023 FTC not observed; FTC blanks (<11 students) set to 0]
  d_fes_2326 : FES FTE 2025-26 minus FES FTE 2022-23
  placebo d_fes_2223 : FES FTE 2022-23 minus FES FTE 2021-22 (pre-HB 1 growth)
Regression: dose_c = a + b * S_c (pp), WLS weights = women 15-44 in 2019 (plan main weight);
also unweighted. HC1 SEs; p-values from t(G-2).  Decision rule (plan §3): no first stage if b <= 0 or t < 2.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
CLEAN, OUT = ROOT / "data" / "clean", ROOT / "output"
e = pd.read_csv(CLEAN / "fl_exposure_county.csv").set_index("fips")
s = pd.read_csv(CLEAN / "fl_scholarships_county_year.csv")
w = pd.read_csv(CLEAN / "fl_women1544_county_year.csv")
e["women_2019"] = w[w.year == 2019].set_index("fips")["women1544"]
e["county"] = w.groupby("fips")["county"].first()

sw = s.pivot(index="fips", columns="school_year_spring", values=["fes_fte", "ftc_students"])
k12 = e.acs_k12_total / 100
e["fes_2223_per100"] = sw[("fes_fte", 2023)] / k12
e["ftc_2223_per100"] = sw[("ftc_students", 2023)].fillna(0) / k12
e["d_fes_2325"] = (sw[("fes_fte", 2025)] - sw[("fes_fte", 2023)]) / k12
e["d_tot_2325"] = (sw[("fes_fte", 2025)] - sw[("fes_fte", 2023)] - sw[("ftc_students", 2023)].fillna(0)) / k12
e["d_fes_2326"] = (sw[("fes_fte", 2026)] - sw[("fes_fte", 2023)]) / k12
e["d_fes_2223"] = (sw[("fes_fte", 2023)] - sw[("fes_fte", 2022)]) / k12
# Step Up For Students 2024-25 headcounts (FTC+FES-EO, FES-UA, PEP), WUSF 2025-06-17
su = pd.read_csv(CLEAN / "fl_stepup_2425_county.csv")
key = e.county.str.replace(" County", "").str.upper().str.replace(r"[^A-Z]", "", regex=True)
su = su.set_index("county_key").reindex(key.values)
su.index = e.index
assert su.total.notna().all(), "Step Up county match failed"
e["stepup_k12_2425"] = su.ftc_fes_eo + su.fes_ua
e["stepup_pep_2425"] = su.pep
e["d_stepup_2325"] = (e.stepup_k12_2425 - sw[("fes_fte", 2023)] - sw[("ftc_students", 2023)].fillna(0)) / k12
e["d_stepup_pep_2325"] = (e.stepup_k12_2425 + e.stepup_pep_2425 - sw[("fes_fte", 2023)]
                          - sw[("ftc_students", 2023)].fillna(0)) / k12
print("Step Up 2024-25 FTC+FES (excl PEP) state total %.0f vs FEFP FES FTE 2024-25 %.0f; implied FTC+other %.0f"
      % (e.stepup_k12_2425.sum(), sw[("fes_fte", 2025)].sum(), e.stepup_k12_2425.sum() - sw[("fes_fte", 2025)].sum()))
print("county ratio StepUp / FEFP FES 2024-25:", (e.stepup_k12_2425 / sw[("fes_fte", 2025)]).describe()[["min","50%","max"]].round(2).to_dict())


def ols(y, x, wt=None):
    X = np.c_[np.ones(len(x)), x]
    wt = np.ones(len(x)) if wt is None else np.asarray(wt, float)
    W = wt / wt.mean()
    XtWX_inv = np.linalg.inv(X.T @ (X * W[:, None]))
    b = XtWX_inv @ X.T @ (W * y)
    u = y - X @ b
    n, k = X.shape
    meat = (X * (W * u)[:, None]).T @ (X * (W * u)[:, None])
    V = XtWX_inv @ meat @ XtWX_inv * n / (n - k)
    se = np.sqrt(V[1, 1])
    t = b[1] / se
    return b[1], se, t, 2 * stats.t.sf(abs(t), n - k)


# ---- (1) exposure comparison ----
print("=== Exposure measures (pp), 67 counties")
cols = ["priv_acs", "priv_pss", "priv_pss1920"]
print(e[cols].describe().loc[["mean", "std", "min", "25%", "50%", "75%", "max"]].round(2).to_string())
print("\nPearson corr:\n", e[cols].corr().round(3).to_string())
print("Spearman corr:\n", e[cols].corr("spearman").round(3).to_string())
print("\nState totals: ACS K-12 private %.0f | PSS 2021-22 K-12 private %.0f | ratio PSS/ACS %.3f" %
      (e.acs_k12_private.sum(), e.pss2122_k12.sum(), e.pss2122_k12.sum() / e.acs_k12_private.sum()))
print("ACS private not in PSS (home school etc.), % of ACS private, across counties:",
      e.acs_minus_pss_share_of_acs_private.describe()[["min", "50%", "max"]].round(1).to_dict())
terc = lambda v: pd.qcut(e[v], 3, labels=["low", "mid", "high"])
print("\nTercile agreement (rows ACS, cols PSS):\n", pd.crosstab(terc("priv_acs"), terc("priv_pss")).to_string())
e["rank_gap"] = e.priv_acs.rank() - e.priv_pss.rank()
print("\nLargest rank disagreements:")
print(e.reindex(e.rank_gap.abs().sort_values(ascending=False).index)[
    ["county", "acs_k12_total", "priv_acs", "priv_pss", "pss2122_n_schools", "rank_gap"]].head(8).round(1).to_string())

# ---- (2) first stage ----
print("\n=== Scholarship levels, state (per 100 K-12 children)")
tot = e.acs_k12_total.sum() / 100
for y, lab in [(2022, "2021-22"), (2023, "2022-23"), (2024, "2023-24"), (2025, "2024-25"), (2026, "2025-26")]:
    ftc = sw[("ftc_students", y)].sum() if y <= 2023 else np.nan
    print(f"  {lab}: FES FTE {sw[('fes_fte', y)].sum():>9,.0f} ({sw[('fes_fte', y)].sum()/tot:5.1f})   "
          f"FTC students {ftc:>9,.0f}" + ("" if np.isnan(ftc) else f" ({ftc/tot:4.1f})"))

res = []
for S in ["priv_acs", "priv_pss"]:
    for y in ["d_fes_2325", "d_tot_2325", "d_stepup_2325", "d_stepup_pep_2325", "d_fes_2326", "d_fes_2223"]:
        for wl, wt in [("weighted", e.women_2019), ("unweighted", None)]:
            b, se, t, p = ols(e[y].values, e[S].values, wt)
            res.append(dict(exposure=S, outcome=y, weights=wl, b_per_pp=b, se=se, t=t, p_t65=p,
                            b_per_10pp=10 * b, mean_outcome=np.average(e[y], weights=wt)))
r = pd.DataFrame(res)
r.round(4).to_csv(OUT / "tables" / "first_stage.csv", index=False)
print("\n=== First stage: outcome = change in scholarships per 100 K-12 children; slope per 10 pp exposure")
print(r[["exposure", "outcome", "weights", "b_per_10pp", "se", "t", "p_t65", "mean_outcome"]]
      .assign(se=lambda d: 10 * d.se).round(3).to_string(index=False))

e.round(4).to_csv(OUT / "tables" / "exposure_and_dose_county.csv")

fig, ax = plt.subplots(1, 3, figsize=(15, 4.3))
sz = np.sqrt(e.women_2019) / 3
ax[0].scatter(e.priv_acs, e.priv_pss, s=sz, alpha=.6); lim = [0, 35]; ax[0].plot(lim, lim, "k", lw=.6)
ax[0].set(xlabel="ACS 2018-22 K-12 private share (%)", ylabel="PSS 2021-22 private share (%)", title="Exposure: ACS vs PSS")
for a, S, lab in [(ax[1], "priv_acs", "ACS"), (ax[2], "priv_pss", "PSS")]:
    a.scatter(e[S], e.d_tot_2325, s=sz, alpha=.6, label="FES 24-25 - (FES+FTC) 22-23")
    a.scatter(e[S], e.d_fes_2223, s=sz, alpha=.4, marker="x", label="placebo: FES 22-23 - FES 21-22")
    a.axhline(0, color="k", lw=.6)
    a.set(xlabel=f"{lab} private share (%)", ylabel="change per 100 K-12 children", title=f"First stage, {lab} exposure")
    a.legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig(OUT / "figures" / "exposure_first_stage.png", dpi=150)
