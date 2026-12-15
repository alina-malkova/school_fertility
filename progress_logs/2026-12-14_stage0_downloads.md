# 2026-12-14 — Stage 0 downloads

Downloaded public raw data into `data/raw/`. Sources, URLs and caveats are in `data/raw/SOURCES.md`. Births were not compared across counties (the Stage 1 plan is not written yet).

- FLHealthCHARTS resident births, county × year, 1989–2026 (2026 provisional)
- NCES PSS public-use files 2017–18, 2019–20, 2021–22, 2023–24
- ACS 2018–22 5-year B14002, Florida counties
- FLDOE FTC quarterly reports, June 2017–June 2023 (series ends June 2023)
- FLDOE FEFP final calculations 2019–20 to 2025–26 (FES FTE by district)

## Open issues
- FTC students after 2023 are probably missing from the FEFP data, so the dose may be incomplete. Consider the Step Up county table.
- The FES FTE in the FEFP files is full-time-equivalent, not headcount.
- Denominators for fertility rates (women 15–44) are not downloaded yet.
- Next: write the Stage 1 plan before building any outcome comparison.

## Denominator: women 15–44 (added later the same day)
- Downloaded the SEER FL 1969–2024 county population and the Census V2025 county age-sex file (see SOURCES.md).
- `code/python/01_women1544_denominator.py` → `data/clean/fl_women1544_county_year.csv` (67 counties × 1989–2025, no missing values).
- Splice check over 2020–24 (Census V2025 vs SEER): state totals agree within 0.5%, but in 2024 the county gaps run from −7.1% to +6.4% (median −1.0%). Using SEER through 2024 and Census only for 2025 would create artificial 2025 jumps in some counties. **Decision for the author:** (a) SEER only, through 2024, drop 2025; (b) Census V2025 for 2020–25 and SEER before that; (c) keep the splice and add a 2025 indicator.

## Denominator comparison (a) vs (b), with no births used
`code/python/02_compare_denominators.py` → `output/tables/denominator_a_vs_b.csv`, `output/figures/denominator_a_vs_b.png`
- (b) adds a 2019→20 break from switching sources: median −1.6 pp, range −12.8 to +6.0 pp (Lafayette is largest). The break itself is unrelated to exposure (corr 0.05).
- The (b) vs (a) gap changes across HB 1, and that change is correlated with exposure: corr(private share, gap shift from 2023–24 vs 2020–22) = −0.42 unweighted and −0.35 weighted by women. It stays at −0.35 after dropping Lafayette and Monroe. The slope is −0.09 to −0.10 pp per pp of private share, about 0.9–1.0% of the denominator between the p10 and p90 counties.
- So the choice of source moves the denominator by about 1% more in high-exposure counties than in low-exposure counties, after HB 1 compared with before. That is the same order as a plausible effect. It needs a decision, and a robustness row with the other series.

## DECISION (author, 2026-12-14): denominator = option (b)
- Main series `women1544`: SEER for 1989–2019, Census Vintage 2025 for 2020–2025.
- Robustness series `women1544_alt_seer`: SEER only, 1989–2024. Report it as a robustness row because the gap between the two is correlated with exposure (see above).
- `data/clean/fl_women1544_county_year.csv` rebuilt. Carry this into the Stage 1 plan, along with a note on the 2019→20 source break (it falls in the COVID year).

## Stage 1 plan drafted
- `notes/stage1_plan_florida.md` (DRAFT, not locked). Seven open decisions are listed in §9.
- Dates confirmed from primary sources: HB 1 signed 2023-03-27, effective 2023-07-01; FES created by SB 7070, approved 2019-05-10, effective 2019-07-01.
- Still to verify: six-week ban effective date, 15-week ban date, controlled open-enrollment start.
