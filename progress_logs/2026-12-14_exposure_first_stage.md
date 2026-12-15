# 2026-12-14 — Dates, exposure comparison, first stage (no births used)

## Decisions taken today (author)
- Denominator: option (b) (see the stage0 log).
- Post = 2024–2025, with 2023 estimated separately.
- Weights: women 15–44 in 2019 (main).
- First stage: run with FES only and the FTC lower bound, then look at the results (done below).
- Policy dates: verified from primary documents (plan §2 updated). Six-week ban effective 2024-05-01 (SB 300 §9 trigger plus the SC2022-1050 opinion of 2024-04-01). 15-week ban 2022-07-01 (HB 5 enrolled). Controlled open enrollment "beginning by the 2017-2018 school year" (HB 7029 enrolled, line 502).
- Still open: the MDE simulation (#4, not answered). Covariates in the main specification or as the fallback (#5, answer "yes" was ambiguous). Exposure choice (#1, pending this comparison).

## Exposure: ACS vs PSS (`code/python/05a_exposure_compare_first_stage.py`)
- Correlation 0.54 (Spearman 0.48). Terciles agree for 33 of 67 counties. PSS 2021–22 vs 2019–20 correlation is 0.85.
- State totals: PSS K–12 private is 0.92 × ACS private.
- The biggest disagreements are in small counties: Holmes (ACS 9.0, PSS 24.2), Sumter (17.7 vs 0.3), Baker (14.9 vs 1.1), Bay (15.1 vs 4.5).
- Reason: PSS counts students where the school is, while ACS counts them where the child lives. Births are counted by where the mother lives, so the measures differ by concept, not only by noise. ACS also includes home school and has sampling error in small counties.
- Parsed scholarship counts match the report totals exactly (FTC June 2017, 2022, 2023; FES 2021–22, 2024–25, 2025–26).

## First stage (pre-specified test 1). Slope per 10 pp exposure, outcome per 100 K–12 children, HC1, t(65)
| exposure | outcome | weighted b (t) | unweighted b (t) |
|---|---|---|---|
| ACS | ΔFES 22-23→24-25 | 3.42 (4.9) | 3.24 (5.7) |
| ACS | ΔFES − FTC base (lower bound) | 1.44 (1.90) | 2.32 (3.6) |
| ACS | placebo ΔFES 21-22→22-23 | 0.79 (3.3) | 0.38 (2.0) |
| PSS | ΔFES 22-23→24-25 | 3.03 (8.6) | 2.29 (3.4) |
| PSS | ΔFES − FTC base (lower bound) | 1.15 (2.6) | 1.32 (2.1) |
| PSS | placebo ΔFES 21-22→22-23 | 0.36 (3.1) | 0.35 (3.3) |

Reading:
- ΔFES alone overstates new money, because it counts FTC students who moved into FES.
- The lower bound understates it, because it subtracts all 2022-23 FTC students as if FTC dropped to zero after 2023.
- The true first stage lies between the two.
- Under the main specification (ACS, weighted), the lower bound has t = 1.90, just below the plan's t ≥ 2 rule.
- Scholarship growth already tracked exposure before HB 1 (placebo t ≈ 3). HB 1 accelerated it: the two-year post change is 3.4 against about 0.8 per year before, for ACS weighted.
- Economic size is small. Even the FES-only upper bound gives about 3.4 extra scholarships per 100 children per 10 pp of exposure.

## Later the same day
- Author: ACS is the main exposure; covariates go in the main specification; MDE approved; look for the Step Up table.
- Step Up 2024-25 county table parsed from WUSF (all checks pass). First stage on Step Up headcounts: 2.15 per 10 pp (t 3.6), which passes.
- Covariates built (ACS 2015–19 income, BA+, density). Births panel built (`03_build_births_panel.py`).
- MDE on 2010–19 births: ACS about 6% of GFR per 10 pp, placebos clean. PSS placebos fail (+3.5%, p ≈ 0). Details are in plan §10.
- **Stage gate:** the Florida county design is likely underpowered. The author decides how to proceed.
