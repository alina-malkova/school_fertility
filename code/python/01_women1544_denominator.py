"""Build Florida county x year population of women aged 15-44 (fertility-rate denominator).

Main series `women1544` (author decision 2026-12-14, option b):
  SEER 1969-2024 file for 1989-2019, Census Vintage 2025 (cc-est2025-agesex-12) for 2020-2025.
Robustness series `women1544_alt_seer` (option a): SEER only, 1989-2024 (missing in 2025).
Comparison of the two: code/python/02_compare_denominators.py.

Output: data/clean/fl_women1544_county_year.csv
"""
from pathlib import Path
import gzip
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW, CLEAN = ROOT / "data" / "raw", ROOT / "data" / "clean"
CLEAN.mkdir(exist_ok=True)

# --- SEER: fixed-width, 26 bytes (layout from seer_pop/popdic.html) ---
rows = []
with gzip.open(RAW / "seer_pop" / "fl.1969_2024.20ages.txt.gz", "rt") as f:
    for line in f:
        year = int(line[0:4])
        if year < 1989:
            continue
        sex, age = int(line[15]), int(line[16:18])
        if sex == 2 and 4 <= age <= 9:  # age codes 04=15-19 ... 09=40-44
            rows.append((year, int(line[6:8]) * 1000 + int(line[8:11]), int(line[18:26])))
seer = (pd.DataFrame(rows, columns=["year", "fips", "pop"])
        .groupby(["fips", "year"], as_index=False)["pop"].sum()
        .rename(columns={"pop": "women1544_seer"}))

# --- Census Vintage 2025: YEAR 2..7 = 7/1/2020..7/1/2025 ---
cen = pd.read_csv(RAW / "census_pep" / "cc-est2025-agesex-12.csv", encoding="latin-1")
cen = cen[cen["YEAR"] >= 2].assign(year=lambda d: d["YEAR"] + 2018,
                                   fips=lambda d: d["STATE"] * 1000 + d["COUNTY"])
cen = cen[["fips", "CTYNAME", "year", "AGE1544_FEM"]].rename(
    columns={"AGE1544_FEM": "women1544_census_v2025", "CTYNAME": "county"})

df = seer.merge(cen, on=["fips", "year"], how="outer")
df["county"] = df.groupby("fips")["county"].transform("first")

# Main (b): SEER through 2019, Census V2025 from 2020. Robustness (a): SEER only.
df["women1544"] = df["women1544_seer"].where(df["year"] <= 2019, df["women1544_census_v2025"])
df["source"] = df["year"].map(lambda y: "SEER 1969-2024" if y <= 2019 else "Census V2025")
df["women1544_alt_seer"] = df["women1544_seer"]

# --- checks ---
print("counties:", df["fips"].nunique(), "| years:", df["year"].min(), "-", df["year"].max())
print("missing women1544:", df["women1544"].isna().sum())
ov = df[df["year"].between(2020, 2024)].dropna(subset=["women1544_seer", "women1544_census_v2025"])
ov = ov.assign(pct=lambda d: 100 * (d["women1544_census_v2025"] / d["women1544_seer"] - 1))
print("2020-24 overlap, Census V2025 vs SEER, % diff by year (state total):")
tot = ov.groupby("year")[["women1544_seer", "women1544_census_v2025"]].sum()
print((100 * (tot["women1544_census_v2025"] / tot["women1544_seer"] - 1)).round(2).to_string())
p24 = ov.loc[ov["year"] == 2024, "pct"]
print(f"county-level % diff, 2024: min {p24.min():.2f}  median {p24.median():.2f}  max {p24.max():.2f}")

df.sort_values(["fips", "year"]).to_csv(CLEAN / "fl_women1544_county_year.csv", index=False)
print("wrote", CLEAN / "fl_women1544_county_year.csv", len(df), "rows")
