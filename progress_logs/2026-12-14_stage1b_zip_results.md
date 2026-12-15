# 2026-12-14: Stage 1b ZIP design, pre-specified tests (run once)

- **Plan:** `notes/stage1b_plan_florida_zip_LOCKED_2026-12-14.md`, locked by the author ("1 yes; 2 weighted; 3 county; 4 yes").
- **Code:** `code/python/06c_zip_prespecified.py`. Log: `~/scf_logs/06c_zip_prespecified.log`.
- **Outputs:** `output/tables/stage1b_zip_prespecified.csv`, `stage1b_zip_event_study.csv`, `output/figures/stage1b_zip_event_study.png`.
- **Birth-order data:** `06d_parse_zip_parity.py`. Raw files are `data/raw/flhealthcharts/*parity0*`, `*parityUNKNOWN*` (DOM extracts). Statewide totals match the grand TOTAL row for every year. Unknown parity is 0.1–1.7% of births per year.
- **Sample:** 844 ZCTAs in 67 counties, 2010–2025, 13,504 ZCTA-years. None were set aside for zero births in any outcome.

All estimates are ×100 log points per 10 pp of ZCTA private share.

| | Main: all births | S1: higher-order | S2: first births |
|---|---|---|---|
| Pre-trend, joint (wild p) | F = 1.13, p(F) 0.352, **0.929** | F = 3.54, p(F) 0.000, **0.419** | F = 1.63, p(F) 0.105, **0.753** |
| Linear pre-trend (wild p) | 0.04/yr, 0.876 | −0.01/yr, 0.955 | 0.11/yr, 0.692 |
| Gate | PASS | PASS | PASS |
| 2023 | 1.03 (1.22), wild p 0.575 | 1.18 (1.42), 0.562 | 0.64 (1.14), 0.719 |
| Post 2024–25 | **1.89 (1.52)**, CI [−1.14, 4.93], wild p 0.354 | **3.09 (2.04)**, CI [−0.98, 7.16], wild p 0.271, Holm 0.543 | **0.33 (1.17)**, CI [−2.00, 2.65], wild p 0.777, Holm 0.777 |
| ZCTA-clustered SE (post) | 1.01 | 1.11 | 1.13 |

## Reading (for the author's gate decision)
- **Main:** the pre-trend gate passes and the post estimate is small, positive and not significant. The 95% CI rules out a decline larger than about 1.1% and a rise larger than about 4.9% per 10 pp.
- **Pre-specified MDE:** 2.6–4.0% per 10 pp. The design is powered against effects of about 4% or more, not 2%.
- **The sign is the opposite of the county design (−5.0).** County × year FE absorb the county-level relative decline.
- **S1 (higher-order births):**
  - This is the largest point estimate, and the event study rises in 2024 (1.6) and 2025 (3.4). That is the pattern the mechanism predicts, but it is not significant.
  - **Caveat 1:** the analytic joint F-test rejects strongly (p < 0.001) while the wild bootstrap does not (0.419). The rule is stated in terms of the wild p.
  - **Caveat 2:** the pre-period event study is not flat. It dips to about −1.6 in 2016–17 and climbs to +0.7 by 2021, so part of the post rise may continue that movement.
- **S2 (first births):** flat. The S1 > S2 ordering is what the mechanism predicts, but neither is significant.
- **Not run yet:** the robustness rows (plan §6) have not been run.

## CORRECTION (same day): code bug, all ZIP numbers above are superseded
- **Bug:** the fixed-effect absorption used unpivoted QR (`np.linalg.qr`) with a diagonal cutoff. ZIP dummies plus county × year dummies are collinear (67 redundant columns). Unpivoted QR then drops the wrong subspace, so the coefficients were slightly off.
- **How it was found:** a statsmodels cross-check while running robustness gave main post 1.799 against 1.894. SVD lstsq and pivoted QR both give 1.7987. The homemade PPML also failed to converge, for the same reason.
- **Fix:** `scipy.linalg.qr(..., pivoting=True)` in 06b, 06c and 06e. The county scripts (05b/05c) are full rank (127 columns, rank 127), so **the county results are unaffected**.
- **Reruns:** 06b, 06c and 06e were rerun with the same seed and draws. The specification, sample and decision rules are unchanged; this corrects a code error, not a specification search. The old outputs are kept in `output/tables/superseded/*_UNPIVOTED_QR_BUG.csv` and in `~/scf_logs/*_UNPIVOTED_QR_BUG.log`.
- **Corrected pre-specified tests** (`06c`), per 10 pp, ×100 log points:

| | Main: all births | S1: higher-order | S2: first births |
|---|---|---|---|
| Joint pre-trend: F, p(F), **wild p** | 1.26, 0.261, **0.899** | 3.79, 0.000, **0.380** | 1.36, 0.207, **0.816** |
| Linear trend, wild p | 0.03/yr, 0.910 | −0.02/yr, 0.921 | 0.10/yr, 0.726 |
| Gate | PASS | PASS | PASS |
| 2023 | 1.12 (1.21), wild p 0.519 | 1.24 (1.43), 0.547 | 0.80 (1.12), 0.619 |
| **Post 2024–25** | **1.80 (1.56)**, CI [−1.31, 4.91], wild p **0.386** | **3.01 (2.08)**, CI [−1.14, 7.15], wild p 0.302, Holm **0.604** | **0.22 (1.20)**, CI [−2.17, 2.61], wild p 0.851, Holm 0.851 |

- **Corrected MDE** (06b, with covariates, county-clustered): 2.65 / 3.53 / 4.15 % per 10 pp for placebo T = 2015/16/17. Placebos: −0.48 / −0.29 / −0.12.
- **Cross-checks:** PPML now converges in 9 iterations and matches statsmodels GLM (births 1.32 vs 1.315; higher-order 2.64 vs 2.640).

## Robustness (plan §6), corrected; `06e_zip_robustness.py`, `output/tables/stage1b_zip_robustness.csv`
Post 2024–25 coefficient, per 10 pp (SE), with wild p (4,999 draws):

| Specification | All births (pre-specified) | S1 higher-order (EXPLORATORY) |
|---|---|---|
| Main | 1.80 (1.56), p 0.39 | 3.01 (2.08), p 0.30 |
| Births threshold 10 / 50 | 1.72 / 1.91 | 2.95 / 3.30 |
| K–12 threshold 100 / 500 | 1.81 / 1.86 | 3.01 / 3.16 |
| Unweighted | 1.36 (1.61), p 0.51 | 1.52 (2.01), p 0.60 |
| No covariates | 3.07 (1.22), p 0.09 | 4.60 (1.48), p 0.04 |
| EB-shrunk exposure (median λ 0.81) | 1.99 (1.98), p 0.42 | 3.89 (2.88), p 0.31 |
| ZCTA clustering | 1.80 (1.02), p 0.06 | 3.01 (1.12), p 0.003 |
| Drop Miami-Dade | 1.25 (1.91), p 0.82 | 2.42 (2.54), p 0.64 |
| PPML, no births threshold (t(66) p) | 1.32 (1.56), p 0.40 | 2.64 (1.96), p 0.18 |

How to read the robustness table:
- **Stable rows:** the point estimates hardly move across sample thresholds, PPML or EB exposure: about +1.3 to +2.0 for all births and +2.4 to +3.9 for S1. None is significant under the pre-specified inference (county clusters).
- **Why "no covariates" is significant:** it is the only row near significance, and the plan rules it out ex ante, because its 2017 pre-period placebo failed (p 0.04).
- **Why "ZCTA clustering" is significant:** it gives smaller SEs. It ignores correlation within counties, so it is reported as secondary per the plan.
- **What shrinks the estimates:** unweighted and dropping Miami-Dade both pull the estimates toward zero. Large and urban ZCTAs, and Miami-Dade in particular, carry part of the estimate.
