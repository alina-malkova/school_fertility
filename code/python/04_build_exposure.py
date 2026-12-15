"""Exposure measures and scholarship panel for the Florida design. Uses no birth data.

Exposure (pre-HB 1):
  priv_acs : ACS 2018-22 5-yr B14002, K-12 private / K-12 enrolled (private incl. home school)
  priv_pss : NCES PSS 2021-22 private K-12 enrollment (K..12, excl. PK and ungraded, x PFNLWT)
             / (PSS private K-12 + ACS public K-12)
  priv_pss1920 : same with PSS 2019-20 (stability check)
Scholarships by county (district = county; district n -> FIPS 2n-1, Dade=13 -> 086):
  ftc_students_<yy> : FLDOE FTC June quarterly reports 2017-2023, "students" (blank <11 -> NaN)
  fes_fte_<yy>      : FEFP final calc, "Family Empowerment Scholarship FTE by Program", Grand Total
Outputs: data/clean/fl_exposure_county.csv, data/clean/fl_scholarships_county_year.csv
"""
from pathlib import Path
import re, subprocess, zipfile
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW, CLEAN = ROOT / "data" / "raw", ROOT / "data" / "clean"


def dist_to_fips(n):
    return 12086 if n == 13 else 12000 + 2 * n - 1


def pdftext(p):
    return subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True).stdout


# ---------- ACS ----------
acs = pd.read_csv(RAW / "acs" / "acsdt5y2022_b14002_FLcounties.dat", sep="|")
c = lambda ks: acs[[f"B14002_E{k:03d}" for k in ks]].sum(axis=1)
acs = pd.DataFrame({
    "fips": acs.GEO_ID.str[-5:].astype(int),
    "acs_k12_public": c([8, 11, 14, 17, 32, 35, 38, 41]),
    "acs_k12_private": c([9, 12, 15, 18, 33, 36, 39, 42]),
})
acs["acs_k12_total"] = acs.acs_k12_public + acs.acs_k12_private
acs["priv_acs"] = 100 * acs.acs_k12_private / acs.acs_k12_total

# ---------- PSS ----------
K12 = ["P160", "P170", "P180"] + [f"P{n}" for n in range(190, 301, 10)]  # K, TK, T1, grades 1-12


def pss_county(zipname):
    z = zipfile.ZipFile(RAW / "nces_pss" / zipname)
    d = pd.read_csv(z.open(z.namelist()[0]), encoding="latin-1", low_memory=False)
    d = d[d.PSTABB == "FL"].copy()
    d["k12"] = d[K12].clip(lower=0).fillna(0).sum(axis=1) * d.PFNLWT
    d["fips"] = 12000 + d.PCNTY.astype(int)
    return d.groupby("fips").agg(k12=("k12", "sum"), n_schools=("k12", "size"))


p22 = pss_county("pss2122_pu_csv.zip").add_prefix("pss2122_")
p20 = pss_county("pss1920_pu_csv.zip").add_prefix("pss1920_")
exp = acs.set_index("fips").join(p22).join(p20)
exp[["pss2122_k12", "pss1920_k12", "pss2122_n_schools", "pss1920_n_schools"]] = \
    exp[["pss2122_k12", "pss1920_k12", "pss2122_n_schools", "pss1920_n_schools"]].fillna(0)
exp["priv_pss"] = 100 * exp.pss2122_k12 / (exp.pss2122_k12 + exp.acs_k12_public)
exp["priv_pss1920"] = 100 * exp.pss1920_k12 / (exp.pss1920_k12 + exp.acs_k12_public)
# implied home school + other: ACS private minus PSS private, share of ACS private
exp["acs_minus_pss_share_of_acs_private"] = 100 * (1 - exp.pss2122_k12 / exp.acs_k12_private)

# ---------- FTC quarterly (June) ----------
ftc_files = {2017: "FTC-June-2017-Q-Report2.pdf", 2018: "FTC-June-2018-Q-Report.pdf",
             2019: "FTC-Jun-2019-Q-Report.pdf", 2020: "FTC-Jun-2020-Q-Report.pdf",
             2021: "FTC-Jun-2021-Q-Report.pdf", 2022: "FTC-Jun-2022-Q-Report.pdf",
             2023: "FTC-Jun-2023-Q-Report.pdf"}
row_re = re.compile(r"^\s*(\d{1,2})\s+([A-Z][A-Z .\-]+?)\s{2,}(\S.*)$")
ftc = {}
for spring, f in ftc_files.items():
    t = pdftext(RAW / "fldoe_ftc_quarterly" / f)
    start = t.find("Participation and Funding by District")
    if start < 0:
        start = t.upper().find("BY DISTRICT")
    block = t[start:start + 12000].splitlines()
    vals = {}
    for ln in block:
        m = row_re.match(ln)
        if m and 1 <= int(m.group(1)) <= 67:
            n = int(m.group(1))
            if n in vals:
                break
            first = m.group(3).split()[0].replace(",", "")
            vals[n] = float(first) if re.fullmatch(r"\d+", first) and "%" not in m.group(3).split()[0] else np.nan
    ftc[spring] = vals
    print(f"FTC {spring}: districts parsed {len(vals)}, students sum {np.nansum(list(vals.values())):,.0f}")

# ---------- FES FTE from FEFP final calcs (school year ending in key year) ----------
fefp_files = {2022: "2122FEFPFinalcalc.pdf", 2023: "22-23FEFPFinalCalc.pdf", 2024: "23-24FEFPFinalCalc.pdf",
              2025: "2425FEFPFinal.pdf", 2026: "25-26FEFPFinalCalc.pdf"}
fes_re = re.compile(r"^\s*(\d{1,2})\s+([A-Za-z][A-Za-z .\-]+?)\s{2,}([\d,.\s]+)$")
fes = {}
for spring, f in fefp_files.items():
    t = pdftext(RAW / "fldoe_fefp_calc" / f)
    i = [m.start() for m in re.finditer("Family Empowerment Scholarship FTE by Program", t)]
    i = i[1] if len(i) > 1 else i[0]  # first hit is table of contents
    vals = {}
    for ln in t[i:i + 15000].splitlines():
        m = fes_re.match(ln)
        if m and 1 <= int(m.group(1)) <= 67:
            n = int(m.group(1))
            if n in vals:
                break
            vals[n] = float(m.group(3).split()[-1].replace(",", ""))
    fes[spring] = vals
    print(f"FES {spring}: districts parsed {len(vals)}, FTE sum {sum(vals.values()):,.0f}")

rows = []
for n in range(1, 68):
    for y in range(2017, 2027):
        rows.append({"fips": dist_to_fips(n), "district_no": n, "school_year_spring": y,
                     "ftc_students": ftc.get(y, {}).get(n, np.nan) if y in ftc else np.nan,
                     "fes_fte": fes.get(y, {}).get(n, np.nan) if y in fes else np.nan})
sch = pd.DataFrame(rows)
sch.to_csv(CLEAN / "fl_scholarships_county_year.csv", index=False)

exp.reset_index().round(4).to_csv(CLEAN / "fl_exposure_county.csv", index=False)
print("wrote exposure", len(exp), "counties; scholarships", len(sch), "rows")
