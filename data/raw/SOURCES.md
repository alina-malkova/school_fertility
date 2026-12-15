# Raw data sources

All accessed 2026-12-14. Files in this folder are never modified; cleaning writes to `data/clean/`.

## flhealthcharts/
- `resident_births_county_year_1989_2026_dl20261214.csv`: resident live births by mother's county of residence × year, 1989–2026. **2026 is provisional (partial year), so drop it.** Includes an "Unknown" county row and a Total row.
  - Source: FLHealthCHARTS Birth Count Query System, standard report "Resident Births by County of Residence (Mother) by Year of Birth", with the Year filter set to (Select All) and exported with the page's CSV export button.
  - URL: https://www.flhealthcharts.gov/FLQUERY_New/Birth/Count
  - The query also has mother's age, race, ethnicity, education, marital status, payer, ZIP and month. Birth order is not a listed dimension, so check the data dictionary.

## nces_pss/
- `pss{1718,1920,2122,2324}_pu_csv.zip`: NCES Private School Universe Survey public-use school-level files (each lists a school's county). 2017–18, 2019–20 and 2021–22 are before HB 1; 2023–24 is after it.
- `layout2017_18.zip`, `layout2019-20.zip`, `layout2021-22.zip`: record layouts. The 2023–24 layout link on the NCES page returns 404 (checked 2026-12-14).
  - URL: https://nces.ed.gov/surveys/pss/pssdata.asp (files under https://nces.ed.gov/surveys/pss/zip/)

## acs/
- `acsdt5y2022_b14002_FLcounties.dat`: ACS 2018–2022 5-year table B14002 (sex × school enrollment × level × public/private), Florida counties only (67 rows plus header). This is the window right before HB 1. Subset with `grep '^0500000US12'` from the national table-based summary file; the file is otherwise unchanged (pipe-delimited, E = estimate, M = MOE).
  - URL: https://www2.census.gov/programs-surveys/acs/summary_file/2022/table-based-SF/data/5YRData/acsdt5y2022-b14002.dat
- `ACS20225YR_Table_Shells.txt`: column labels.
  - URL: https://www2.census.gov/programs-surveys/acs/summary_file/2022/table-based-SF/documentation/ACS20225YR_Table_Shells.txt
- Note: the Census API now returns "Missing Key" without an API key, so the summary file was used instead.

## fldoe_ftc_quarterly/
- June FTC (Florida Tax Credit Scholarship) quarterly reports, 2017–2023. Table "FTC Student Participation and Funding by District" gives students and funding by district (district = county). Districts with fewer than 11 students are blank.
  - Index: https://www.fldoe.org/schools/school-choice/k-12-scholarship-programs/ftc/quarterly-reports.stml
  - Files: https://www.fldoe.org/core/fileparse.php/7558/urlt/<filename>
  - **FLDOE stopped posting these after June 2023.** fldoe.org returns 403 to curl; the files were fetched through a browser.

## fldoe_fefp_calc/
- FEFP Final Calculations, 2019–20 through 2025–26. Table "Family Empowerment Scholarship FTE by Program" (p. 14 in 2024–25) gives FES FTE by district each year. Gives the post-HB 1 scholarship counts.
  - Index: https://www.fldoe.org/finance/fl-edu-finance-program-fefp/fl-edu-finance-program-fefp-calculatio.stml
  - Caveat: these are FTE, not headcount. Check whether FES-UA and FES-EO are pooled. FTC students after 2023 are funded by tax credits and are probably **not** in the FEFP, so the totals after 2023 may miss FTC (and PEP). To check.

## seer_pop/
- `fl.1969_2024.20ages.txt.gz`: SEER county population estimates for Florida by year, race (W/B/Other), sex and 5-year age group, 1969–2024 (Census-based, NCI-adjusted). `popdic.html` is the record layout (fixed width, 26 bytes).
  - URL: https://seer.cancer.gov/popdata/yr1969_2024.20ages/fl.1969_2024.20ages.txt.gz (index: https://seer.cancer.gov/popdata/download.html)

## census_pep/
- `cc-est2025-agesex-12.csv`: Census Vintage 2025 county population by age and sex, Florida, 2020–2025. It has an `AGE1544_FEM` column. YEAR codes: 1 = 4/1/2020 base, 2–7 = 7/1/2020–7/1/2025. The layout is in `CC-EST2025-AGESEX.pdf`.
  - URL: https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/counties/asrh/cc-est2025-agesex-12.csv

## Not yet obtained
- Step Up For Students county table 2024–25 (FTC/FES-EO, FES-UA, PEP). Reported by WUSF/WLRN, 2025-06-17: https://www.wusf.org/education/2025-06-17/more-florida-kids-attend-school-of-choice-rather-than-neighborhood-public-school . This is an advocacy-group figure, so FLDOE numbers are preferred.

## Added 2026-12-14 (later)
- `flhealthcharts/resident_births_county_zip_year_1989_2026_dl20261214.csv`: FLQUERY Birth Count, rows = County of Residence (Mother) × ZIPCODE (the flat attribute is hidden in the field list; I un-hid it in the page and checked it), columns = all years. Extracted from the rendered pivot table, because the server CSV export returned "An error has occurred" for this size. Checks are in `06a_parse_zip_births.py` (exact match to the county totals).
- `stepup_wusf/wusf_2025-06-17_scholarship_enrollment_by_county_2024-25.html`: WUSF article page (Central Florida Public Media, 2025-06-17) with the table "24-25 Scholarship Enrollment By County, compiled by Step Up For Students". Columns: FTC and FES-EO (combined), FES-UA, PEP, TOTAL. URL: https://www.wusf.org/education/2025-06-17/more-florida-kids-attend-school-of-choice-rather-than-neighborhood-public-school . I found no primary Step Up data file.
- `acs2019/`: ACS 2015–19 5-year B19013, B15003, B01003, Florida counties (prototype table-based files): https://www2.census.gov/programs-surveys/acs/summary_file/2019/prototype/5YRData/
- `gazetteer/2019_gaz_counties_12.txt`: https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2019_Gazetteer/
- `acs_zcta/`: ACS 2018–22 B14002 and B01001, and ACS 2017–21 B19013, B15003, B01003, Florida ZCTAs (32xxx–34xxx), table-based summary files on www2.census.gov.
- `geo_rel/`: 2020 ZCTA–county relationship file (FL rows) https://www2.census.gov/geo/docs/maps-data/data/rel2020/zcta520/tab20_zcta520_county20_natl.txt ; 2020 ZCTA gazetteer.

## census_pep_national/ (downloaded 2026-12-14)
- `co-est2019-alldata.csv` (V2019, 2010–2019) and `co-est2025-alldata.csv` (V2025, 2020–2025): county totals and components, including BIRTHSyyyy. Source: https://www2.census.gov/programs-surveys/popest/datasets/{2010-2019,2020-2025}/counties/totals/ . Layout: `CO-EST2025-ALLDATA.pdf`.
- `cc-est2025-agesex-all.csv` (V2025, 2020–2025; AGE1544_FEM) and `agesex2019/cc-est2019-agesex-XX.csv` (V2019, 51 states, 2010–2019).
- `methods-statement-v2025.pdf`: https://www2.census.gov/programs-surveys/popest/technical-documentation/methodology/2020-2025/methods-statement-v2025.pdf
- **CAVEAT (methods statement, "Births and Deaths"):**
  - PEP years run July 1 to June 30. 2010 and 2020 are partial (Apr–Jun).
  - V2025 county births for 2024–2025 are NCHS provisional **state** totals distributed to counties with the 2023 county distribution. Within-state county variation after 2023 is therefore not observed.
  - **PEP county births are unusable as a post-2023 outcome.** They are usable through 2023, and as state totals.
  - Connecticut moved to planning regions from V2022, so the county series breaks.

## cdc_wonder/ (downloaded 2026-12-15)
Source: CDC WONDER, Natality 2016–2025 expanded (D149), https://wonder.cdc.gov/natality-expanded-current.html . The data-use restrictions were accepted on 2026-12-15 with the author's approval. **Do not publish any statistic based on 1–9 births.**
- `natality_expanded_2016_2025_county_year_dl20261215.tsv`: births, female population 15–44 and fertility rate, by county of residence × year.
  - 578 named counties (population ≥ 100k in the 2010 Census, a fixed set), plus one "Unidentified Counties" row per state.
  - Named counties hold about 79% of births.
  - National totals equal the NCHS final counts (e.g. 2019 3,747,540; 2024 3,628,934). 2025 is in the final "expanded" file.
  - Connecticut 2022–25: population, and so rates, are not available for legacy counties.
- `natality_expanded_2016_2025_county_year_birthorder_1_unknown_dl20261215.tsv`: births by county × year × live birth order ∈ {1, Unknown}. Higher-order births = total − first − unknown.
  - 3,203 suppressed cells (1–9 births).
  - The file was saved from the results-page export. Chrome left the download as an unfinalised temp file, `~/Downloads/.com.google.Chrome.0RVzFS`. Two earlier identical copies differ only in the query timestamp.
- A grouped County × Year × all birth orders query timed out on WONDER.
