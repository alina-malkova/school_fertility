# Stage 1 plan: Florida HB 1 and county fertility

**Status: LOCKED 2026-12-14 by author ("do a"), with §10 amendments. Copy: `notes/stage1_plan_florida_LOCKED_2026-12-14.md`.** Earlier status: Nothing here has been run. No births have been compared across counties. Once the author approves the open decisions (§9), change the status to LOCKED with the date, and save a read-only dated copy (`notes/stage1_plan_florida_LOCKED_<date>.md`) before running anything. After locking, the pre-specified tests (§6) run once and are reported before any other specification.

Drafted 2026-12-14.

---

## 1. Question

Did making Florida's private-school scholarships universal (HB 1, 2023) raise fertility more in counties where more children already attended private school before the policy?

Mechanism. HB 1 removed the income limit, so families already paying tuition receive a scholarship of roughly $8k per child per year (figure to be checked against an FLDOE source). Families who expect to use private school also see a lower expected cost for each additional child. Both channels are larger where the private share was already high. Pre-policy private share is the exposure measure. Pre-policy scholarship use is not, because it was income-tested and is mechanically low in rich counties.

## 2. Event and timing

| Item | Date | Source | Status |
|---|---|---|---|
| HB 1 (Ch. 2023-16) signed by Governor | 2023-03-27 | https://flsenate.gov/Session/Bill/2023/1 ; https://flsenate.gov/Session/Bill/2023/1/Analyses/h0001z1.CIS.PDF (accessed 2026-12-14) | ✅ primary |
| HB 1 effective | 2023-07-01 (first school year 2023–24) | same | ✅ primary |
| FES created (SB 7070, Ch. 2019-23), income-tested, first year 2019–20 | approved 2019-05-10, effective 2019-07-01 | https://flsenate.gov/Session/Bill/2019/7070/ByVersion (accessed 2026-12-14) | ✅ primary |
| Controlled open enrollment, statewide (HB 7029, Ch. 2016-237, amending s. 1002.31) | "Beginning by the 2017-2018 school year" | Enrolled text, line 502: https://flsenate.gov/Session/Bill/2016/7029/BillText/er/PDF (accessed 2026-12-14) | ✅ primary |
| 15-week abortion ban (HB 5, Ch. 2022-69) | 2022-07-01: "This act shall take effect July 1, 2022." | Enrolled text: https://www.flsenate.gov/Session/Bill/2022/5/BillText/er/PDF (accessed 2026-12-14) | ✅ primary |
| FL Supreme Court, *Planned Parenthood of SW & Central FL v. State*, SC2022-1050, upholds the 15-week ban | decided 2024-04-01 | Opinion text, dated April 1, 2024 (copy hosted by petitioners' counsel ACLU): https://assets.aclu.org/live/uploads/2022/06/SCOFL-Opinion-Planned-Parenthood-of-Southwest-and-Central-Florida-et-al.-v.-State-of-Florida-et-al.-.pdf (accessed 2026-12-14). The official flcourts URL returned 404. | ✅ court opinion (non-court host) |
| Six-week ban (SB 300, Ch. 2023-21) | **2024-05-01**. Section 9: takes effect "30 days after" a decision in SC2022-1050 that leaves the 15-week ban in effect; 2024-04-01 + 30 days | Enrolled text: https://www.flsenate.gov/Session/Bill/2023/300/BillText/er/HTML (accessed 2026-12-14) | ✅ primary (date derived from the statute's trigger plus the ruling date) |

**Conception timing.** Births in calendar year *t* were conceived roughly from April of *t*−1 to March of *t*. HB 1 passed both chambers on 2023-03-17 and 2023-03-23 and was signed 2023-03-27. The bill was filed in January 2023, so announcement effects could start then.

- **2023 births:** conceived before passage or within weeks of signing. **Treated as an anticipation / placebo year** and estimated separately, not pooled into "post".
- **2024 births:** the first full year conceived after signing. **Post = 2024–2025.**
- **2026 births:** provisional. Excluded; added as an update once final.

The six-week ban applies to births from about late 2024 onward. It applied to every county on the same date, so year fixed effects absorb its average effect. The differential exposure to the ban is handled in §7.

## 3. Exposure (treatment intensity)

**Main: S_c = K–12 private-school share, ACS 2018–2022 5-year (table B14002), in percentage points.** This is the last 5-year window that ends before HB 1.
- Range across 67 counties: 3.5 to 33.0, median 13.8, p10–p90 from 8.7 to 18.3. These come from `02_compare_denominators.py` output, which uses no births.
- Known issue: the ACS counts home-schooled children as private. Florida home schooling is large, and those families only became eligible later, through PEP.

**Alternative (robustness): PSS 2021–22 private enrollment, K–12, divided by (PSS private + public K–12 enrollment).** Public enrollment would come from FLDOE membership or the ACS public count. This excludes home school. Building it still needs PSS county aggregation and a public denominator.

**Binary version (robustness):** top tercile versus bottom tercile of S_c.

**First stage (runs before the main test and uses no births).** Does S_c predict the post-HB 1 increase in scholarship use per K–12 child?
- Δ(FES FTE + FTC) per K–12 child, from 2022–23 to 2024–25.
- Caveat: FTC counts after 2023 are not in the downloaded data (FLDOE reports end June 2023, and the FEFP files list FES only), so the first stage uses FES FTE alone unless the gap is filled.
- If there is no first stage (slope ≤ 0 or t < 2), the design has no bite: **stop and report**.

## 4. Outcomes

**Primary (one only):** log general fertility rate. GFR_ct = 1,000 × resident births / women 15–44.
- Births: FLHealthCHARTS resident births by county of the mother's residence.
- Women 15–44: `women1544` (main = SEER through 2019 plus Census Vintage 2025 for 2020–25; decision of 2026-12-14).

**Secondary** (reported with Romano–Wolf adjusted p-values as a family):
1. log births (count), with no denominator.
2. Age-specific rates, 25–34 and 35–44. Needs births by mother's age, which is in FLQUERY, and age-specific denominators, which are in the same SEER and Census files.
3. Births to mothers with a bachelor's degree or more. These families are more likely to use private school, so this is a dose check. Needs a denominator by education, which is not available by county and year. So it is in counts only, with the count of births to mothers without a degree as a within-county control (triple difference).
4. Higher-order births (2nd or later). **Not available**: birth order is not a dimension in FLQUERY. It needs the FL DOH microdata request, so it is deferred to Phase 1b.

## 5. Sample and window

- 67 counties × 2010–2025 (13 pre years, 2010–2022; anticipation year 2023; post years 2024–2025). Starting in 2010 avoids the uneven county-level housing bust of 2007–09.
- Robustness: 2015–2025.
- Drop rows for the "Unknown" county.

## 6. Model, inference and pre-specified tests

**Event study (main figure):**
log GFR_ct = α_c + λ_t + Σ_{k≠2022} β_k · (S_c × 1[t=k]) + ε_ct
Weighted by women 15–44 in 2019 (fixed weights). S_c is in pp; results are reported per 10 pp.

**Pooled (main estimate):**
log GFR_ct = α_c + λ_t + β_23 · S_c·1[t=2023] + β · S_c·1[t∈{2024,2025}] + ε_ct

**Inference** (CLAUDE.md rule 10):
- Standard errors clustered by county (G = 67), with p-values from t(66).
- Wild cluster bootstrap (Rademacher, 9,999 draws, seed 20261214).
- Randomization inference as a complement: permute S_c across counties, 5,000 draws.

**Pre-specified tests, run once and in this order:**
1. **First stage** (§3).
2. **Pre-trend:** joint test that β_2010 … β_2021 = 0 (wild bootstrap Wald test). Also a linear trend in S_c over 2010–2022.
3. **Anticipation/placebo:** β_23 = 0.
4. **Main:** H0: β = 0, two-sided, α = 0.05, wild cluster bootstrap p-value.

**Decision rule:**
- **Pre-trend fails** (joint p < 0.10, or a clear linear pre-trend): the main estimate is not interpreted. Report it, then run the pre-registered fallback, which adds year × baseline covariates (§7a). If the fallback also fails, the Florida design stops and work moves to the national design.
- **First stage passes, pre-trends pass, and β > 0 with p < 0.05:** the result is a positive finding. Move to the secondary outcomes, then the national design.
- **β not significant:** report the 95% CI per 10 pp and compare it with the MDE (below).
  - An **informative null** is a CI that rules out effects as large as the benchmarks. The benchmarks are still unverified (Israel free preschool, about 1.5%).
  - Otherwise Florida is **underpowered**: go to the national design.
- **β < 0 and significant:** report it. It could reflect a quantity–quality trade-off; do not reinterpret it.

**MDE (needs author approval, see §9-4):** simulate the MDE using only 2010–2019 outcomes. Placebo treatment years assigned within the pre-period give the null distribution and the power at 80%. The simulation uses only pre-policy years, but it does use births across counties, so it needs an explicit OK.

## 7. Threats and pre-registered robustness

a. **Private share tracks income, education and urban status.** COVID's effect on fertility and the 2020–23 in-migration boom both varied along these lines. **Fallback / robustness:** year × baseline covariates, all measured before 2020: county median household income, bachelor's-degree share, and urban share, from ACS 2014–18. Also year × 2019 GFR level, to allow convergence.
b. **The six-week ban (May 2024) varies by county**, through distance to the nearest out-of-state provider and the baseline abortion rate. Robustness: year × distance to the nearest out-of-state abortion facility in 2023. Data to build: the ANSIRH/Myers abortion facility database, plus AHCA abortion counts by county of residence if they exist (to check).
c. **The 15-week ban (July 2022)** affects 2023 births, a further reason to keep 2023 separate.
d. **Gradual earlier choice expansion** (FES in 2019 and later FTC increases) is part of the pre-period. If high-S counties expanded early, the pre-trends would show it.
e. **Denominator choice:** re-run the main estimate with `women1544_alt_seer` (SEER only, through 2024). The gap between the two series is correlated with S_c, with correlation −0.35 to −0.42 (`output/tables/denominator_a_vs_b.csv`). This is a **required** robustness row.
f. **Unusual counties:** drop Sumter (The Villages, which is age-skewed), counties with fewer than 2,000 women 15–44, and counties hit by Hurricane Ian in 2022 (Lee and Charlotte). Each is dropped separately.
g. **Estimator:** PPML on births with log women 15–44 as an offset; unweighted OLS.
h. **Alternative exposure:** the PSS-based share; the tercile split.

## 8. Code and outputs (to write after locking)

- `03_build_births_panel.py`: births CSV → `data/clean/fl_births_county_year.csv`.
- `04_build_exposure.py`: ACS share (main), PSS share (alternative), and the scholarship first-stage table.
- `05_prespecified_tests.py`: §6 tests 1–4, run once. Output: `output/tables/stage1_prespecified.csv`, with the event-study figure.
- Python only. Use `pyfixest` for fixed effects and `wildboottest` for the wild bootstrap; both need to be installed and checked.

## 9. Open decisions for the author (to resolve before locking)

1. **Exposure:** ACS 2018–22 K–12 private share as the main measure (proposed), or the PSS-based share, which excludes home school?
2. **Post window:** 2024–2025 with 2023 separate (proposed), or include 2023 in post?
3. **Weights:** weight by women 15–44 in 2019 (proposed) or run unweighted?
4. **MDE simulation:** OK to use 2010–2019 births across counties to compute the MDE before locking?
5. **Covariates:** run the main specification without year × covariates and keep them as the fallback (proposed), or include them in the main specification from the start? Private share is strongly tied to income, so there is a case for the main specification to include them.
6. **FTC gap:** run the first stage with FES only (proposed), or wait for an FLDOE records request for FTC counts by district after 2023?
7. ~~Remaining dates~~: done 2026-12-14, see §2.

---

## 10. Amendments and results so far (2026-12-14, author decisions). These override the sections above where they conflict.

**Decisions**
- §3 exposure: **main = ACS 2018–22 K–12 private share; PSS-based share = robustness.**
- §2 post window: 2024–2025, with 2023 estimated separately (as proposed).
- §6 weights: women 15–44 in 2019 (as proposed).
- §6/§7a covariates: **year × baseline covariates are in the MAIN specification**, not held as a fallback. The covariates are ln median household income, BA+ share and ln population density, all from ACS 2015–19 (`fl_covariates_county.csv`). Density replaces "urban share" because the 2010/2020 urban tables aren't available without the Census API. The 2015–19 window replaces 2014–18 because the 2015–19 file is the one available without the API. The specification without covariates becomes a robustness row.
- §9-4: MDE from 2010–2019 births approved and run (below).
- §9-6: FTC gap partly filled with the Step Up For Students 2024–25 county table (FTC+FES-EO, FES-UA, PEP headcounts), as published in WUSF 2025-06-17 (`data/raw/stepup_wusf/`, `data/clean/fl_stepup_2425_county.csv`). Caveat: Step Up is not the only scholarship-funding organization (AAA Scholarship Foundation is another), so its counts are lower bounds.
- §9-7: all dates verified (§2).

**Correlation of covariates with exposure** (no births): ACS share vs ln income 0.08, BA+ 0.12, ln density 0.20. PSS share: 0.10, 0.25, 0.32.

**First stage (test 1). Done; ACS, weighted, per 10 pp, change per 100 K–12 children 2022-23 → 2024-25:**
- FES FTE only: 3.42 (t 4.9). This is an upper bound, because it counts FTC students who moved into FES.
- Step Up headcount (FTC+FES) minus the (FES+FTC) base: **2.15 (t 3.6)**. This is the preferred measure.
- FES minus the FTC base: 1.44 (t 1.9). This is a lower bound.
- Pre-HB 1 placebo (FES 2021-22 → 2022-23): 0.79 (t 3.3).
- **Passes the t ≥ 2 rule on the preferred measure.** The dose is small, though: about 2 extra scholarships per 100 children per 10 pp.

**MDE (2010–2019 births only; `05b_mde_preperiod.py`, `output/tables/mde_preperiod.csv`).** Placebo event years T = 2015–2017, main specification:
- ACS: MDE ≈ **5.7–6.7% of GFR per 10 pp** (clustered SE) or 4.6–4.8% (randomization SD). Across the p10–p90 exposure gap of 9.6 pp it is about 5.5–6.5%. Placebo estimates are near zero (−1.3% to +0.05%, randomization p 0.43–0.98).
- PSS: MDE ≈ 3.8% per 10 pp, but the **placebo estimates are +3.4 to +3.7% per 10 pp with randomization p ≈ 0.00 in every placebo year**. High-PSS counties had rising fertility before HB 1. PSS exposure fails the placebo, which is a further reason to keep it as robustness only.
- Reading: with the main exposure, the county design can only detect effects of about 6% of GFR per 10 pp. The benchmark from the unverified literature summary is about 1.5% (Israel free preschool), and the first-stage dose is only about 2 scholarships per 100 children per 10 pp. **The Florida county design is very likely underpowered for plausible effects.** Its CI will bound large effects only.
