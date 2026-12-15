"""ZCTA exposure, covariates, weights and county assignment for the Stage 1b ZIP design. No births.
Output: data/clean/fl_zcta_exposure.csv
"""
from pathlib import Path
import zipfile
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
R, CLEAN = ROOT / "data" / "raw", ROOT / "data" / "clean"


def acs(name):
    d = pd.read_csv(R / "acs_zcta" / name, sep="|")
    d["zcta"] = d.GEO_ID.str[-5:]
    return d.set_index("zcta")


e = acs("acsdt5y2022_b14002_FLzcta.dat")
E = lambda d, ks: d[[f"{d.columns[1][:6]}_E{k:03d}" for k in ks]].sum(axis=1)
M = lambda d, ks: np.sqrt((d[[f"{d.columns[1][:6]}_M{k:03d}" for k in ks]] ** 2).sum(axis=1))
pub, prv = [8, 11, 14, 17, 32, 35, 38, 41], [9, 12, 15, 18, 33, 36, 39, 42]
z = pd.DataFrame(index=e.index)
z["k12_public"], z["k12_private"] = E(e, pub), E(e, prv)
z["k12_total"] = z.k12_public + z.k12_private
z["priv_share"] = 100 * z.k12_private / z.k12_total
z["k12_private_moe"] = M(e, prv)  # approx. (root-sum-of-squares)
# approximate SE of the share (ACS proportion formula, MOE/1.645)
se_num, se_den = z.k12_private_moe / 1.645, M(e, pub + prv) / 1.645
p = z.priv_share / 100
z["priv_share_se"] = 100 * np.sqrt(np.clip(se_num**2 - p**2 * se_den**2, 0, None)) / z.k12_total

w = acs("acsdt5y2022_b01001_FLzcta.dat")
z["women1544"] = E(w, range(30, 39))  # B01001_030..038 = female 15-17 ... 40-44 (039 = 45-49)

inc, edu, pop = acs("acsdt5y2021_b19013_FLzcta.dat"), acs("acsdt5y2021_b15003_FLzcta.dat"), acs("acsdt5y2021_b01003_FLzcta.dat")
z["ln_medinc_1721"] = np.log(pd.to_numeric(inc.B19013_E001, errors="coerce").where(lambda s: s > 0))
z["ba_plus_1721"] = 100 * edu[[f"B15003_E0{k}" for k in (22, 23, 24, 25)]].sum(axis=1) / edu.B15003_E001.replace(0, np.nan)
gz = zipfile.ZipFile(R / "geo_rel" / "2020_Gaz_zcta_national.zip")
g = pd.read_csv(gz.open(gz.namelist()[0]), sep="\t", dtype={"GEOID": str})
g.columns = g.columns.str.strip()
z["ln_density_1721"] = np.log(pop.B01003_E001 / g.set_index("GEOID").ALAND_SQMI.reindex(z.index)).replace(-np.inf, np.nan)

rel = pd.read_csv(R / "geo_rel" / "tab20_zcta520_county20_FL.txt", sep="|", dtype=str, encoding="utf-8-sig")
rel = rel[rel.GEOID_ZCTA5_20.notna() & (rel.GEOID_ZCTA5_20 != "")]
rel["area"] = rel.AREALAND_PART.astype(float)
rel["share"] = rel.area / rel.groupby("GEOID_ZCTA5_20").area.transform("sum")
top = rel.sort_values("share", ascending=False).drop_duplicates("GEOID_ZCTA5_20").set_index("GEOID_ZCTA5_20")
z["fips"] = top.GEOID_COUNTY_20.reindex(z.index).astype(float)
z["county_land_share"] = top.share.reindex(z.index)
z["n_counties"] = rel.groupby("GEOID_ZCTA5_20").size().reindex(z.index)

z.index.name = "zcta"
z.round(5).to_csv(CLEAN / "fl_zcta_exposure.csv")
ok = z[z.fips.notna() & (z.k12_total >= 200)]
print(f"ZCTAs: {len(z)} | in FL county: {z.fips.notna().sum()} | with K-12 >= 200: {len(ok)}")
print(f"counties covered: {ok.fips.nunique()} | ZCTAs per county: median {ok.groupby('fips').size().median():.0f}")
print("private share (K-12>=200):", ok.priv_share.describe()[["mean", "std", "min", "25%", "50%", "75%", "max"]].round(2).to_dict())
dm = ok.priv_share - ok.groupby("fips").priv_share.transform("mean")
print(f"within-county SD of private share: {dm.std():.2f} pp (county design: SD across counties 4.46)")
print("median share SE (pp):", round(ok.priv_share_se.median(), 2), "| reliability approx:",
      round(1 - (ok.priv_share_se**2).mean() / ok.priv_share.var(), 3),
      "| within-county reliability approx:", round(1 - (ok.priv_share_se**2).mean() / dm.var(), 3))
print("covariate missing:", ok[["ln_medinc_1721", "ba_plus_1721", "ln_density_1721"]].isna().sum().to_dict())
