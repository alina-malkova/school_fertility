"""Parse the Step Up For Students 2024-25 scholarship enrollment-by-county table published in
WUSF (2025-06-17) into data/clean/fl_stepup_2425_county.csv.  Columns: FTC and FES-EO (combined),
FES-UA, PEP, TOTAL; headcounts.  Checks: 67 counties, row sums, state total row."""
from pathlib import Path
import re, html
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
t = (ROOT / "data/raw/stepup_wusf/wusf_2025-06-17_scholarship_enrollment_by_county_2024-25.html").read_text(errors="ignore")
tab = t[t.find("<table"):t.find("</table>")]
rows = []
for tr in re.findall(r"<tr.*?</tr>", tab, flags=re.S):
    cells = [html.unescape(re.sub("<[^>]+>", "", c)).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, flags=re.S)]
    if cells:
        rows.append(cells)
hdr = next(r for r in rows if "County" in r)
body = [r for r in rows if len(r) == 5 and r[1].replace(",", "").isdigit()]
d = pd.DataFrame(body, columns=["county", "ftc_fes_eo", "fes_ua", "pep", "total"])
for c in d.columns[1:]:
    d[c] = d[c].str.replace(",", "").astype(int)
tot = d[d.county.str.upper().str.contains("TOTAL")]
d = d[~d.county.str.upper().str.contains("TOTAL")].copy()
d["county_key"] = d.county.str.upper().str.replace(r"[^A-Z]", "", regex=True).replace({"DADE": "MIAMIDADE", "DESOTO": "DESOTO"})
print("header:", hdr, "| counties:", len(d))
print("row sums ok:", ((d.ftc_fes_eo + d.fes_ua + d.pep) == d.total).all())
print("column sums vs TOTAL row:", d[["ftc_fes_eo", "fes_ua", "pep", "total"]].sum().tolist(), tot.iloc[:, 1:].values.tolist())
d.to_csv(ROOT / "data/clean/fl_stepup_2425_county.csv", index=False)
