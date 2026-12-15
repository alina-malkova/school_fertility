# 2026-12-14 — Stage 1 Florida county design: pre-specified tests (run once)

Plan: `notes/stage1_plan_florida_LOCKED_2026-12-14.md` (locked by the author: "do a"). Script: `code/python/05c_prespecified_tests.py`. Outputs: `output/tables/stage1_prespecified.csv`, `stage1_event_study.csv`, `output/figures/stage1_event_study.png`.

Per 10 pp of ACS private share, ×100 log GFR. Main specification: weighted, year × covariates, 2010–2025.
1. First stage: Step Up headcount +2.15 per 100 K–12 children (t 3.59). **PASS**
2. Pre-trends: joint F(12,66) = 3.34, p = 0.001; wild p = 0.092. Linear trend −0.28/yr (wild p 0.29). **FAIL** (rule: joint p < 0.10).
   The event study shows a slow relative decline in high-exposure counties: about +3 to +5 in 2010–18, falling to 0 by 2022, and continuing after.
3. 2023 anticipation: −4.19 (2.64), wild p 0.151, RI p 0.017.
4. Main, post 2024–25: −4.99 (2.85), 95% CI [−10.68, 0.70], wild p 0.106, RI p 0.000. Over the p10→p90 gap (9.6 pp): −4.8% [−10.3, 0.7].
   The negative "effect" already appears in 2023, before any response to HB 1 could show up in births. Against 2022 alone, 2024 and 2025 are −2.7 and −1.7, the continuation of the pre-trend.

**Decision rule outcome:** the pre-trend gate fails. The fallback (year × covariates) is already part of the main specification (§10 amendment), so under the locked rule **the Florida county design stops here**. The main estimate is not interpreted as causal. There is no sign of a positive effect.

Robustness (reported for completeness, not interpreted):
- SEER-only denominator −7.2 (wild p 0.02).
- No covariates −8.2 (0.015).
- Unweighted −2.2 (0.51).
- PSS exposure −2.3 (0.20).
- Drop Lee −2.5 (0.24); Lee was hit by Hurricane Ian in Sept 2022.
- Other drops −5.1 to −5.6.
- 2015–2025 window −4.4.
- Tercile split −4.1.
The required denominator row moves the estimate by 2.2.

Not run: year × distance to out-of-state abortion provider (§7b; data not built); PPML (§7g).
Note: the RI p-values are much smaller than the wild-bootstrap p-values (the permutation SD is smaller than the clustered SE, as in the MDE run). Neither is meaningful while the pre-trends fail.

## (b) ZIP design, same day
- Draft plan: `notes/stage1b_plan_florida_zip.md` (DRAFT).
- ZIP births obtained (1989–2025, exact match to county totals). ZCTA exposure and covariates built.
- Pre-period MDE with covariates: 2.6–4.0% per 10 pp (county-clustered), placebos clean. This is a clear gain over the county design (about 6%). See plan §10.
- Found: FLQUERY has a "Previous Live Births" dimension (birth order). This makes Phase 1c possible.
- Waiting on the author: §9 decisions, then lock and run.
