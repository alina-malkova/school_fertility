"""Parse FLQUERY births by county x ZIP x Previous Live Births (parity 0 and UNKNOWN files, DOM extracts
2026-12-14) and add to the ZIP panel: births_first (parity 0), births_unknown, births_higher
= births - first - unknown. Plan: notes/stage1b_plan_florida_zip_LOCKED_2026-12-14.md §11.4.
Checks: parity-0 statewide yearly totals vs grand TOTAL row; births_higher >= 0 everywhere.
"""
from pathlib import Path
import csv
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
R = ROOT / "data/raw/flhealthcharts"
num = lambda s: int(s.replace(",", "")) if s.strip() else 0


def parse(f, label):
    rows = list(csv.reader(f.open()))
    years = rows[1]
    ny = len(years)
    recs, county, zipc, grand = [], None, None, None
    for r in rows[2:]:
        if len(r) == ny + 3:
            county, zipc, r = r[0], r[1], r[2:]
        elif len(r) == ny + 2:
            if r[0] == "TOTAL":                       # county subtotal for this parity: not a ZIP
                continue
            zipc, r = r[0], r[1:]
        elif len(r) == ny + 1:
            if r[0] == "TOTAL":
                grand = [num(x) for x in r[1:]]       # last one seen = grand total
            continue
        else:
            continue
        assert r[0].upper() == label, r[:2]
        for y, v in zip(years, r[1:]):
            if y.isdigit():
                recs.append((county, zipc, int(y), num(v)))
    d = pd.DataFrame(recs, columns=["county", "zip", "year", "n"])
    tot = d.groupby("year").n.sum()
    g = {int(y): v for y, v in zip(years, grand) if y.isdigit()}
    bad = sum(tot.get(y, 0) != v for y, v in g.items())
    print(f"{label}: {len(d)} rows, {d.zip.nunique()} ZIPs; statewide-year mismatches vs grand total: {bad}")
    return d


p0 = parse(R / "resident_births_county_zip_parity0_year_1989_2026_dl20261214.csv", "0")
pu = parse(R / "resident_births_county_zip_parityUNKNOWN_year_1989_2026_dl20261214.csv", "UNKNOWN")
agg = lambda d, n: d[d.zip.str.fullmatch(r"3[234]\d{3}")].groupby(["zip", "year"]).n.sum().rename(n)
b = pd.read_csv(ROOT / "data/clean/fl_births_zip_year.csv", dtype={"zip": str}).set_index(["zip", "year"])
b = b.join(agg(p0, "births_first")).join(agg(pu, "births_unknown")).fillna({"births_first": 0, "births_unknown": 0})
b["births_higher"] = b.births - b.births_first - b.births_unknown
assert (b.births_higher >= 0).all(), b[b.births_higher < 0].head()
s = b.reset_index()
s = s[s.year.between(2010, 2025)].groupby("year")[["births", "births_first", "births_higher", "births_unknown"]].sum()
s["unknown_share"] = (s.births_unknown / s.births).round(4)
print(s.to_string())
b[["births_first", "births_unknown", "births_higher"]] = b[["births_first", "births_unknown", "births_higher"]].astype(int)
b.reset_index().to_csv(ROOT / "data/clean/fl_births_zip_year.csv", index=False)
print("updated data/clean/fl_births_zip_year.csv")
