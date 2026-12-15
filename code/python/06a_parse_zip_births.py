"""Parse FLQUERY resident births by county of residence x residence ZIP x year (DOM extract of the
pivot, 2026-12-14) -> data/clean/fl_births_zip_year.csv (zip, year, births, n_counties).
Births are summed over county of residence within ZIP (a ZIP can straddle counties).
Checks: ZIP rows add up to each county's TOTAL row and to the county-year births file.
2026 (provisional) dropped. ZIP '99999' / non-5-digit codes are kept in the check, dropped from output.
"""
from pathlib import Path
import csv
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
f = ROOT / "data/raw/flhealthcharts/resident_births_county_zip_year_1989_2026_dl20261214.csv"
rows = list(csv.reader(f.open()))
years = rows[1]                                  # 1989..2025, '2026 (PROVISIONAL)', 'Total'
ny = len(years)
num = lambda s: int(s.replace(",", "")) if s.strip() else 0
recs, totals, county = [], {}, None
for r in rows[2:]:
    if len(r) == ny + 2 and r[0] != "TOTAL":     # county, zip, values
        county, r = r[0], r[1:]
    if r[0] == "TOTAL":
        if len(r) == ny + 1 and county is not None:
            totals.setdefault(county, [num(x) for x in r[1:]])
        continue
    zipc, vals = r[0], [num(x) for x in r[1:]]
    assert len(vals) == ny, (county, r[:3])
    for y, v in zip(years, vals):
        if y.isdigit():
            recs.append((county, zipc, int(y), v))
d = pd.DataFrame(recs, columns=["county", "zip", "year", "births"])

# check 1: ZIP rows sum to county TOTAL rows (per year)
chk = d.groupby(["county", "year"]).births.sum().unstack()
bad = 0
for c, tv in totals.items():
    for y, v in zip(years, tv):
        if y.isdigit() and chk.loc[c, int(y)] != v:
            bad += 1
print(f"counties parsed: {d.county.nunique()} | ZIP codes: {d.zip.nunique()} | ZIP-row vs county TOTAL mismatches: {bad}")

# check 2: against county-year file
cy = pd.read_csv(ROOT / "data/clean/fl_births_county_year.csv")
key = lambda s: s.str.upper().str.replace("SAINT ", "ST. ").str.replace(r"[^A-Z]", "", regex=True)
a = d.assign(k=key(d.county)).groupby(["k", "year"]).births.sum()
b = cy.assign(k=key(cy.county.str.replace(" County", ""))).set_index(["k", "year"]).births
j = pd.concat([a.rename("zipsum"), b.rename("county_file")], axis=1).dropna()
print(f"county-years compared: {len(j)} | exact matches: {(j.zipsum == j.county_file).mean():.4f} | "
      f"max abs diff: {(j.zipsum - j.county_file).abs().max():.0f}")

ok = d.zip.str.fullmatch(r"3[234]\d{3}")
print(f"births in non-FL/unknown ZIP codes (dropped), share 2010-2025: "
      f"{d.loc[~ok & (d.year >= 2010), 'births'].sum() / d.loc[d.year >= 2010, 'births'].sum():.4f}")
out = (d[ok].groupby(["zip", "year"]).agg(births=("births", "sum"), n_counties=("county", "nunique")).reset_index())
out.to_csv(ROOT / "data/clean/fl_births_zip_year.csv", index=False)
print("wrote", len(out), "rows;", out.zip.nunique(), "ZIPs")
