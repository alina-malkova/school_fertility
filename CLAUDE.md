# CLAUDE.md: School choice and fertility

Author: Alina Malkova (Florida Tech).

## Overview
When good schools of choice (free public charters, magnets, open enrollment, or publicly funded private-school scholarships) stand in for private tuition or expensive housing in a good school zone, each child costs less in expectation. Does that raise fertility? No existing study links US school choice to births (literature scan, Dec 2026: `notes/literature_and_data_scan.md`).

Designs, in order:
1. **Florida (phase 1).** HB 1 (2023) made Family Empowerment / FTC scholarships universal. County × year births (FLHealthCHARTS, 1989–) by exposure = pre-2023 private-school enrollment share (NCES PSS / ACS). Second event: statewide controlled open enrollment from 2017–18. Florida's 2024 six-week abortion ban hit all counties at once, so year effects absorb its average effect. Housing channel: did the school-zone price premium in the Florida MLS shrink after 2023?
2. **National.** Staggered adoption of universal private choice (~17 states) with Callaway–Sant'Anna on county births (CDC WONDER; restricted NCHS all-county files for counties < 100k). Dobbs bans are the main confounder (AR and WV adopted both) and must be controlled for explicitly.
3. **Lotteries (phase 2).** Charlotte-Mecklenburg magnet lottery with sibling guarantee: winning a seat for the first child lowers the expected cost of the next one. Compare later births of winners and losers. Needs a CMS data agreement + NCERDC birth-record link + NC State Center for Health Statistics for subsequent births.

## Rules
1. **Stage gates.** Stage 0 (data checks) and each first look end with a decision that belongs to the author. Do not move to the next stage without it.
2. **Fix the plan before looking.** Event, exposure, outcomes, window, model and decision rule are written down before any outcome is compared across counties. Pre-specified tests are run once; report them before any other specification.
3. **Dates and sources from primary documents**, never from memory: statutes, Step Up For Students / FLDOE reports, EdChoice program dates, abortion-ban effective dates. Record URL and access date for each.
4. **Every number in a draft comes from code output.** Never hand-type results.
5. **Literature numbers must be checked against the paper.** The numbers in `notes/literature_and_data_scan.md` came from automated summaries; verify before citing.
6. **Python only.** Stata licence expired Oct 2026. `code/stata` and `code/R` exist for the template only.
7. **Restricted microdata stay out of OneDrive** (NCHS restricted files, FL DOH birth-certificate microdata, NCERDC, PSID geocode, MLS). Keep them in a local folder, e.g. `~/scf_local/`. Only public aggregates go into `data/raw/`.
8. **Never modify `data/raw/`.** Cleaning writes to `data/clean/`.
9. **Logs outside OneDrive.** Long-open log files inside the synced folder come back empty.
10. **Inference.** Cluster by county (Florida: 67 clusters → report t(G−1) p-values and wild cluster bootstrap); national: cluster by state.
11. Don't commit unless asked.
