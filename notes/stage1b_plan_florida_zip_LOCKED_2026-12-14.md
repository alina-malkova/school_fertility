# Stage 1b plan: Florida HB 1, ZIP (ZCTA)-level design

**Status: LOCKED 2026-12-14 by author (§9 answered: thresholds yes, weighted, county clusters, add birth order). Copy: `notes/stage1b_plan_florida_zip_LOCKED_2026-12-14.md`.** Earlier status: DRAFT. Drafted 2026-12-14 after the county design failed its pre-trend gate (`progress_logs/2026-12-14_stage1_county_results.md`). Only the pre-period power check (§7) may run before locking; the author approved it ("do b"). It uses 2010–2019 births only.

Event, timing (2023 separate; post = 2024–2025), dates and sources are as in the locked county plan (`notes/stage1_plan_florida_LOCKED_2026-12-14.md` §2).

## 1. Why ZIP
The county design had (i) little exposure variation (SD 4.5 pp across 67 counties), giving an MDE of about 6% per 10 pp, and (ii) a slow relative decline in high-exposure counties that began before HB 1.

A ZIP design with **county × year fixed effects** uses only within-county differences in private share. Every county-level shock and trend is absorbed: the county pre-trend found in Stage 1, county differences in exposure to the 2024 six-week ban (distance to providers), hurricanes, COVID and migration waves. There are also far more units, and private share varies much more across ZIPs.

## 2. Units and data
- **Births:** FLHealthCHARTS FLQUERY, resident births by mother's residence ZIP × year, 1989–2025 (downloaded 2026-12-14; 2026 provisional dropped). The ZIP dimension is grouped under the county the ZIP is assigned to.
- **ZIP → ZCTA:** match on the 5-digit code. ZIPs with no ZCTA (PO boxes, unique ZIPs) are dropped, and the share of births dropped is reported.
- **ZCTA → county:** the county with the largest land-area share of the ZCTA (Census 2020 ZCTA–county relationship file, `data/raw/geo_rel/`).
- **Exposure S_z:** ACS 2018–22 5-year B14002, K–12 private share, by ZCTA (`data/raw/acs_zcta/`). This is the same concept as the county main exposure.
- **Covariates X_z:** ACS 2017–21 5-year ln median household income (B19013), BA+ share (B15003), ln density (B01003 / 2020 Gazetteer land area). This is the earliest table-based ZCTA vintage available without the API. It overlaps 2020–21 but ends before HB 1.
- **Weights:** women 15–44 by ZCTA, ACS 2018–22 B01001.

## 3. Sample
ZCTAs with (a) a county match, (b) at least 200 K–12 children enrolled (ACS 2018–22), so that S_z isn't mostly sampling noise, and (c) on average at least 25 births per year in 2015–2019, so that log births are well defined. Years 2010–2025.

## 4. Model (main)
log births_zt = α_z + δ_{c(z),t} + Σ_t θ_t·X_z·1[t] + β_23·S_z·1[t=2023] + β·S_z·1[t∈{2024,2025}] + ε_zt

Event-study version: S_z × year dummies, with 2022 as the reference.
- **Weights:** women 15–44 (ACS 2018–22).
- **Inference:** clustered by county (67 clusters) with t(66) p-values, plus a wild cluster bootstrap (Rademacher, 9,999 draws, seed 20261214). Clustering by ZCTA is reported as secondary.
- Estimates are reported per 10 pp of S_z, as ×100 log points.

There is no annual ZCTA denominator, so the outcome is log births. ZCTA fixed effects absorb levels. Year × X_z absorbs trends that track income, education and density. County × year fixed effects absorb county-level population trends.

## 5. Pre-specified tests (run once, in this order, after locking)
1. **First stage:** scholarship counts exist only by county, so there is no ZCTA first stage. The county first stage (+2.15 per 100 children per 10 pp, t = 3.6) is the evidence that exposure predicts take-up. **This is a known limitation.**
2. **Pre-trends:** joint Wald test of the S × year coefficients for 2010–2021 (wild bootstrap), plus a linear trend over 2010–2022. **Fail if either p < 0.10.** On failure, stop: covariates are already in the main specification, so no fallback is left.
3. **2023 anticipation:** β_23 = 0.
4. **Main:** H0: β = 0, two-sided, α = 0.05, wild-bootstrap p-value. The CI is interpreted against the MDE (§7) as in county plan §6.

## 6. Robustness (after the tests)
- PPML on births, all matched ZCTAs with no births threshold
- Births thresholds of 10 and 50
- K–12 thresholds of 100 and 500
- Unweighted
- No covariates
- Exposure shrunk toward the county mean (empirical Bayes using the ACS MOE)
- Clustering by ZCTA
- Dropping Miami-Dade, the largest county

## 7. Power check (pre-period only; approved)
Placebo event years T = 2015–2017 (anticipation T, post T+1..T+2), using data cut off at 2019 when loaded. The MDE is (t.975 + t.80) × the county-clustered SE, plus a permutation SD that permutes S_z **within county**.

## 8. Phase 1c (new): birth order
FLQUERY has a **"Previous Live Births"** dimension, which `notes/stage1_plan_florida.md` §4 had wrongly listed as unavailable. Higher-order births (≥1 previous live birth) are the outcome the mechanism predicts most sharply: a cheaper next child. This should be its own short pre-specified plan (county and ZIP level). Note that the county results above are already known, so a county-level birth-order analysis is not blind.

## 9. Decisions for the author (before locking)
1. The thresholds in §3: at least 200 K–12 children and at least 25 births per year.
2. Weights by women 15–44 (proposed) or unweighted.
3. Main clustering by county (proposed; matches CLAUDE.md rule 10) or by ZCTA.
4. Whether to write the Phase 1c birth-order plan now.

## 10. Pre-period power check: results (2026-12-14; 2010–2019 births only)
Data built:
- ZIP births: `06a_parse_zip_births.py`. ZIP rows add up exactly to every county TOTAL row and to the county-year file. 99.9% of 2010–19 births fall in ZIPs that are ZCTAs.
- ZCTA exposure: `06_build_zcta_exposure.py`. 876 ZCTAs with K–12 ≥ 200, across all 67 counties, median 7 per county. Within-county SD of private share is **8.9 pp** (the county design had 4.5 across counties). The approximate within-county reliability given ACS sampling error is **0.68**, so expect attenuation of about 1/0.68.

The sample at the draft thresholds is 844 ZCTAs. Results (`06b_zip_mde_preperiod.py`, `output/tables/zip_mde_preperiod.csv`), per 10 pp:

| spec | placebo T | placebo b | MDE (county-clustered) | MDE (permutation within county) | perm p |
|---|---|---|---|---|---|
| main (covariates) | 2015 | −0.42 | 2.59 | 1.22 | 0.33 |
| main (covariates) | 2016 | −0.06 | 3.34 | 1.22 | 0.88 |
| main (covariates) | 2017 | −0.06 | 4.04 | 1.37 | 0.91 |
| no covariates | 2015 | −0.00 | 1.56 | 1.23 | 0.99 |
| no covariates | 2016 | 0.45 | 2.28 | 1.26 | 0.35 |
| no covariates | 2017 | 1.00 | 2.54 | 1.39 | **0.04** |

Reading:
- With covariates, the placebos are clean.
- The MDE is about **2.6–4.0% per 10 pp** with county clustering, against about 6% in the county design, and about 1.2–1.4% by within-county permutation.
- Correcting for measurement error, the true-effect MDE is roughly 3.8–5.9% (clustered) or about 1.9% (permutation).
- Without covariates, the 2017 placebo is significant, which supports keeping covariates in the main specification.
- The county-clustered SE grows with the number of years, so the full 2010–2025 run will have an MDE somewhere in this range.

## 11. Author decisions and additions at locking (2026-12-14)
1. Thresholds as in §3: K–12 ≥ 200 and mean births 2015–19 ≥ 25. **Kept.**
2. Weights: women 15–44 (ACS 2018–22). **Kept.**
3. Main clustering: county (67), t(66), wild cluster bootstrap. **Kept.** ZCTA clustering is secondary.
4. **Secondary outcomes (birth order), pre-specified now, before any birth-order data is downloaded or seen:**
   - Source: the FLQUERY "Previous Live Births" dimension, by mother's residence ZIP × year, 2010–2025.
   - S1 = log higher-order births (≥ 1 previous live birth). This is the outcome the mechanism predicts most sharply: a cheaper *next* child.
   - S2 = log first births (0 previous live births).
   - Births with unknown previous live births are excluded from both.
   - Same sample (§3), model (§4), weights and inference. ZCTA-years with zero births in an outcome are dropped, and the count is reported.
   - Report the pooled post β for S1 and S2 with wild-bootstrap p-values and **Holm-adjusted** p across {S1, S2}, plus the event study for S1.
   - The pre-trend rule (§5-2) applies to each outcome. An outcome that fails its pre-trend gate is reported but not interpreted.
   - The secondary outcomes are reported only after tests 1–4 for the main outcome.
5. Bootstrap draws are processed in chunks (memory). Draws: 9,999 for the main tests; 4,999 for the secondary outcomes and robustness rows.
