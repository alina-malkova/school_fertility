"""Compare two splices of the women-15-44 denominator. No birth data used.

(a) SEER only, 1989-2024.
(b) SEER 1989-2019, Census Vintage 2025 for 2020-2025.

Checks:
 1. Size of the source break in (b) at 2019->2020 vs SEER's own 2019->2020 growth.
 2. County-level gap b/a - 1 over 2020-2024 (the years where they differ).
 3. Whether the gap is correlated with treatment exposure (pre-HB1 K-12 private share, ACS 2018-22),
    which is what would make the choice matter for the Florida design.
 4. Whether the gap moves across the HB 1 date (2020-22 mean vs 2023-24 mean).
Outputs: output/tables/denominator_a_vs_b.csv, output/figures/denominator_a_vs_b.png
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
d = pd.read_csv(ROOT / "data" / "clean" / "fl_women1544_county_year.csv")

a = d[d.year <= 2024][["fips", "county", "year", "women1544_seer"]].rename(columns={"women1544_seer": "a"})
b = d.assign(b=np.where(d.year <= 2019, d.women1544_seer, d.women1544_census_v2025))[["fips", "year", "b"]]
m = a.merge(b, on=["fips", "year"], how="outer")
m["county"] = m.groupby("fips")["county"].transform("first")

# 1. break at 2019->2020
w = m.pivot(index="fips", columns="year", values=["a", "b"])
g = pd.DataFrame({
    "a_growth_19_20": 100 * (w[("a", 2020)] / w[("a", 2019)] - 1),
    "b_growth_19_20": 100 * (w[("b", 2020)] / w[("a", 2019)] - 1),
    "a_growth_18_19": 100 * (w[("a", 2019)] / w[("a", 2018)] - 1),
})
g["b_break"] = g.b_growth_19_20 - g.a_growth_19_20

# 2. gap b vs a, 2020-2024
ov = m[m.year.between(2020, 2024)].assign(gap=lambda x: 100 * (x.b / x.a - 1))
gap = ov.pivot(index="fips", columns="year", values="gap").add_prefix("gap_")
gap["gap_pre_20_22"] = gap[["gap_2020", "gap_2021", "gap_2022"]].mean(axis=1)
gap["gap_post_23_24"] = gap[["gap_2023", "gap_2024"]].mean(axis=1)
gap["gap_shift"] = gap.gap_post_23_24 - gap.gap_pre_20_22

# 3. exposure: K-12 private share, ACS 2018-22 B14002 (both sexes; K, 1-4, 5-8, 9-12)
acs = pd.read_csv(ROOT / "data" / "raw" / "acs" / "acsdt5y2022_b14002_FLcounties.dat", sep="|")
pub = [8, 11, 14, 17, 32, 35, 38, 41]
prv = [9, 12, 15, 18, 33, 36, 39, 42]
col = lambda k: f"B14002_E{k:03d}"
acs["fips"] = acs.GEO_ID.str[-5:].astype(int)
acs["priv_share"] = 100 * acs[[col(k) for k in prv]].sum(1) / acs[[col(k) for k in pub + prv]].sum(1)
acs["women_2019"] = acs.fips.map(w[("a", 2019)])

t = g.join(gap).join(acs.set_index("fips")[["priv_share", "women_2019"]])
t.insert(0, "county", m.groupby("fips")["county"].first())
t.round(3).to_csv(ROOT / "output" / "tables" / "denominator_a_vs_b.csv")

def wcorr(x, y, wt):
    x, y = x - np.average(x, weights=wt), y - np.average(y, weights=wt)
    return np.average(x * y, weights=wt) / np.sqrt(np.average(x**2, weights=wt) * np.average(y**2, weights=wt))

q = lambda s: f"min {s.min():6.2f}  p10 {s.quantile(.1):6.2f}  med {s.median():6.2f}  p90 {s.quantile(.9):6.2f}  max {s.max():6.2f}"
print("=== 1. Source break, 2019->2020 growth of women 15-44 (%, 67 counties)")
print("  SEER 2018->19      ", q(t.a_growth_18_19))
print("  (a) SEER 2019->20  ", q(t.a_growth_19_20))
print("  (b) splice 2019->20", q(t.b_growth_19_20))
print("  break (b)-(a)      ", q(t.b_break))
print("\n=== 2. Gap (b)/(a)-1, % by year")
for y in range(2020, 2025):
    print(f"  {y}", q(t[f'gap_{y}']))
print("  shift (2023-24 mean) - (2020-22 mean)", q(t.gap_shift))
print("\n=== 3. Correlation with exposure (K-12 private share, ACS 2018-22)")
print("  private share:", q(t.priv_share))
for v in ["b_break", "gap_2024", "gap_shift"]:
    print(f"  corr(priv_share, {v:9s}) unweighted {t.priv_share.corr(t[v]):6.3f}"
          f"   weighted by women {wcorr(t.priv_share, t[v], t.women_2019):6.3f}")
print("\n=== Largest |gap_shift| counties")
print(t.reindex(t.gap_shift.abs().sort_values(ascending=False).index)
      [["county", "women_2019", "priv_share", "b_break", "gap_2022", "gap_2024", "gap_shift"]].head(8).round(2).to_string())

# figure
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for f, r in ov.groupby("fips"):
    ax[0].plot(r.year, r.gap, color="0.6", lw=0.7)
ax[0].plot(ov.groupby("year").gap.median(), color="C0", lw=2, label="median county")
ax[0].axhline(0, color="k", lw=0.6); ax[0].axvline(2022.5, color="C3", ls="--", lw=0.8)
ax[0].set(title="(b) Census V2025 vs (a) SEER, women 15-44", xlabel="year", ylabel="% difference")
ax[0].legend(frameon=False); ax[0].set_xticks(range(2020, 2025))
ax[1].scatter(t.priv_share, t.gap_shift, s=np.sqrt(t.women_2019) / 3, alpha=0.6)
ax[1].axhline(0, color="k", lw=0.6)
ax[1].set(title="Gap shift across HB 1 vs exposure", xlabel="K-12 private share, ACS 2018-22 (%)",
          ylabel="gap 2023-24 minus gap 2020-22 (pp)")
fig.tight_layout()
fig.savefig(ROOT / "output" / "figures" / "denominator_a_vs_b.png", dpi=150)
