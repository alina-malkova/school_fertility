# Literature and data scan (from Claude chat, December 2026)

Caveat: the paper numbers below came from automated summaries of full texts, not from reading the texts. Check each against the paper before citing. Meng et al. 2026 was read as an abstract only.

## Research question
When good public schools of choice stand in for private tuition, each child costs less, and families may have more children.

## Literature
- **No direct US study** links school choice (charters, magnets, open enrollment, vouchers, ESAs) to births. EdChoice reports a 0.34 correlation between state school choice and birth rate, which mostly reflects which states adopt choice.
- **Free places can raise births.** Israel: a year of free preschool was worth ~$6,600–9,000 to Jewish families and led to ~1.5% more children after 8 years (De La Vega & Schlosser 2024). Closest test of the idea.
- **Quantity–quality offset.** Rosenwald schools: more women became mothers, but mothers had fewer children; total fertility barely moved (Aaronson, Lange & Mazumder 2014). Saved tuition may go into enrichment, not more kids.
- **East Asia education-cost evidence.** Korea model: ~22% tax on education spending + small child allowance raises fertility ~11% (Kim, Tertilt & Yum 2024). China 2021 tutoring ban: respondents expected 7–8% more children (Meng et al. 2026, abstract only; SSRN https://doi.org/10.2139/ssrn.4980022, get PDF).
- **Allocation mechanism.** Korean elite admission by lottery instead of test would add 0.24 children per couple, ~8× cash transfers (Kim 2026, arXiv preprint). By analogy, lottery-filled charter seats fit the idea better than exam schools.
- **Housing channel.** Rising house prices: renters have fewer babies, owners more (Dettling & Kearney 2014). Inter-district transfer raised home values in districts near better schools (Brunner, Cho & Reback 2012). No study connects choice, housing costs and births.
- **Confounder.** Post-Dobbs bans raised births ~2.3% (Dench, Pineda-Torres & Myers 2024). AR and WV adopted both bans and near-universal choice.

## Designs
1. National: ~17 states with universal private choice, staggered → Callaway–Sant'Anna on county births; exposure = pre-policy county private-school share; control for abortion-ban dates.
2. Lotteries with sibling priority: first child wins → next child cheaper → compare later births of winners and losers.

## Data
### Florida (start here)
- Births: FLHealthCHARTS resident births by county since 1989; birth query also at ZIP and tract. FL DOH birth-certificate microdata on request (has birth order).
- Shock and dose: HB 1 universal scholarships 2023. Step Up For Students enrollment by county (e.g., ~14,000 scholarship students in Brevard 2024–25). Average 2024–25 awards ~$7,700–8,500. Pre-policy private share: NCES Private School Universe Survey or ACS 5-year.
- Dobbs: FL 2024 six-week ban hit all counties at once, so year FE absorb its average effect.
- Public-choice event: statewide controlled open enrollment from 2017–18.
- Housing: own Florida MLS → did the good-school-zone premium shrink after 2023?

### National
- CDC WONDER county births by month, mother's age, race, education; final 2025 data out. Counties < 100k suppressed → NCHS restricted all-county files.
- Program timing: EdChoice "ABCs of School Choice". Charter/magnet openings: NCES CCD. Abortion-ban dates as controls.

### Household microdata
- ACS PUMS: births in past 12 months, child's public vs private school, PUMA. Home schooling is grouped with private.
- PSID + pending geocode: birth histories, education spending, local choice exposure. Only long panel.
- California: births by ZIP × month 2011–2024 (public), pairs with CA MLS.

## North Carolina lottery feasibility
- **Charlotte-Mecklenburg (best fit).** Free Montessori, STEAM, immersion magnets. Sibling guarantee at all magnets except early/middle colleges. Choice since 2002–03; 2014–15 guide already describes sibling guarantee. Lottery records matched to NSC before (Deming et al. 2014). Caveats: 2026 lottery results delayed by technical problems; magnet overhaul mostly in 2027–28.
- **Wake County.** Kindergartners guaranteed seat with older sibling, but only ~10% of remaining seats by straight lottery; rest by priorities with random tie-breaks (Morrill et al. 2023, NC State + Wake analyst).
- **Charters.** Own lotteries; sibling priority allowed by law (GS 115C-218.45). No statewide applicant file.
- **Opportunity Scholarships.** 2014: ~5,500 applicants, lottery cut to 2,400, favoring siblings and military families. Now: renewals first, then lottery number within income tiers; Tier 1 up to $7,468.
- **Linking to births.** Duke NCERDC has matched school records to birth records for NC-born children since 1987 (identifies the applicant's mother). Shares only for education-policy research. Mother's later births: NC State Center for Health Statistics (protocol review; sometimes State Registrar approval).
- **Path.** CMS lottery files (research agreement) → NCERDC link to birth records → SCHS for later births. Only NC-born applicants link. Cheap first check: ask NCERDC whether the birth match includes a mother ID (younger siblings show up at enrollment; ~5-yr lag; misses private-school siblings).
- openICPSR 2002 Charlotte lottery package not opened: https://doi.org/10.3886/E112750V1
