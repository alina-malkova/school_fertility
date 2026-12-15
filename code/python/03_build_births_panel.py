"""FLHealthCHARTS resident births (county x year) + covariates -> clean panels.

Outputs
  data/clean/fl_births_county_year.csv : fips, county, year, births (1989-2025; 2026 provisional dropped;
                                         'Unknown' and 'Total' rows dropped)
  data/clean/fl_covariates_county.csv  : pre-2020 baseline covariates for year x covariate controls
      ln_medinc_1519   ACS 2015-19 B19013 median household income (log)
      ba_plus_1519     ACS 2015-19 B15003 share 25+ with bachelor's or more (%)
      ln_density_1519  log(ACS 2015-19 B01003 population / 2019 Gazetteer land sq mi)
"""
from pathlib import Path
import zipfile
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW, CLEAN = ROOT / "data" / "raw", ROOT / "data" / "clean"

# ---- births ----
f = RAW / "flhealthcharts" / "resident_births_county_year_1989_2026_dl20261214.csv"
lines = f.read_text().splitlines()
hdr_i = next(i for i, l in enumerate(lines) if l.startswith("Year of Birth"))
hdr = lines[hdr_i].rstrip(",").split(",")
rows = [l.rstrip(",").split(",") for l in lines[hdr_i + 1:] if l.strip()]
b = pd.DataFrame(rows, columns=hdr).rename(columns={"Year of Birth": "county"})
b = b[~b.county.str.lower().isin(["unknown", "total"])]
years = [c for c in hdr[1:] if c.isdigit()]  # drops '2026 (provisional)' and 'Total'
b = b.melt(id_vars="county", value_vars=years, var_name="year", value_name="births")
b["year"] = b.year.astype(int)
b["births"] = pd.to_numeric(b.births, errors="coerce")

w = pd.read_csv(CLEAN / "fl_women1544_county_year.csv")
names = w.groupby("fips").county.first()
key = lambda s: s.str.replace(" County", "", regex=False).str.replace("Saint ", "St. ", regex=False).str.upper().str.replace(r"[^A-Z]", "", regex=True)
m = pd.Series(names.index, index=key(names).values)
b["fips"] = key(b.county).map(m)
assert b.fips.notna().all(), b.loc[b.fips.isna(), "county"].unique()
assert b.fips.nunique() == 67 and b.births.notna().all()
b[["fips", "county", "year", "births"]].sort_values(["fips", "year"]).to_csv(CLEAN / "fl_births_county_year.csv", index=False)
print("births panel:", b.fips.nunique(), "counties,", b.year.min(), "-", b.year.max(), "| rows", len(b))

# ---- covariates ----
def acs(t):
    d = pd.read_csv(RAW / "acs2019" / f"acsdt5y2019_{t}_FLcounties.dat", sep="|")
    d["fips"] = d.GEO_ID.str[-5:].astype(int)
    return d.set_index("fips")

inc, edu, pop = acs("b19013"), acs("b15003"), acs("b01003")
cov = pd.DataFrame(index=inc.index)
cov["ln_medinc_1519"] = np.log(inc.B19013_E001.astype(float))
cov["ba_plus_1519"] = 100 * edu[[f"B15003_E0{k}" for k in (22, 23, 24, 25)]].sum(axis=1) / edu.B15003_E001
g = pd.read_csv(RAW / "gazetteer" / "2019_gaz_counties_12.txt", sep="\t", dtype={"GEOID": str})
g.columns = g.columns.str.strip()
g = g[g.USPS == "FL"].assign(fips=lambda d: d.GEOID.astype(int)).set_index("fips")
cov["ln_density_1519"] = np.log(pop.B01003_E001 / g.ALAND_SQMI)
assert len(cov) == 67 and cov.notna().all().all()
cov.round(5).to_csv(CLEAN / "fl_covariates_county.csv")
print(cov.describe().round(2).to_string())
