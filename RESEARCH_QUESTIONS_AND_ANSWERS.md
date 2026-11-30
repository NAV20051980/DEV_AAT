# Public School Dropout and Retention Rates in India

## Research questions and answers

These are the default dashboard slices. Jurisdiction summaries are unweighted unless stated otherwise.

### Q1. How did national secondary dropout change within each reporting period?

**Objective** — Describe changes before and after the reporting break.

**Dataset, years and scope** — `app_national_rates.csv` · 2019-20 to 2025-26 · All Managements · n = 7

**Preparation** — Select national Secondary dropout, Total gender and All Categories. Split by reporting series.

**Visualization** — [Segmented line](docs/figures/Q01.html)

**Observation** — school wise 2019-20–2021-22: 16.1% to 12.6% (-3.5 pp); student wise 2022-23–2025-26: 16.4% to 9.5% (-6.9 pp).

**Answer** — Secondary dropout fell between the first and last available observations in each reporting period.

**Interpretation** — Read slopes and endpoints within each reporting segment.

**Limitation** — The 2022–23 methods are different. The lines cannot estimate change across the break.

**Sources** — [S21469447e25e](https://dashboard.udiseplus.gov.in/udiseplus-archive/assets/images/pdf/UDISE%2B2019_20_Booklet.pdf), [Sa79fc17631ed](https://dashboard.udiseplus.gov.in/udiseplus-archive/assets/images/pdf/UDISE%2B2020_21_Booklet.pdf), [Sdd40eaf91667](https://dashboard.udiseplus.gov.in/udiseplus-archive/assets/images/pdf/UDISE%2B2021_22_Booklet.pdf), [S6aede9d7dd3b](https://dashboard.udiseplus.gov.in/report-new-v.6-demo2025/static/media/UDISE%2B2022_23_Booklet_existing.d209e7c7516d77939da9.pdf), [Sc8ba78146341](https://dashboard.udiseplus.gov.in/report-new-v.11-demo2025/static/media/UDISE%2B2023_24_Booklet_nep.f2ab818294eb169c0adc.pdf), [S6aca757c4a79](https://dashboard.udiseplus.gov.in/report-new-v.11-demo2025/static/media/UDISE%2B2024_25_Booklet_existing.118ba29d4773e6372f72.pdf), [Sdca1c773e913](https://api.udiseplus.gov.in/udise-fms/api/fileUpload/getDocument/dcf2021/UDISE_Report_2025_26_Existing_Structure.pdf).

### Q2. Which standard stage had the highest national dropout rate in a common reporting year?

**Objective** — Compare three stage rates within the same year.

**Dataset, years and scope** — `app_national_rates.csv` · 2025-26 · All Managements · n = 3

**Preparation** — Keep national Total and All Categories with all three standard stages present.

**Visualization** — [Ordered bars](docs/figures/Q02.html)

**Observation** — Primary 0.3%, Upper Primary 3.6%, Secondary 9.5%.

**Answer** — Secondary recorded the highest rate at 9.5%.

**Interpretation** — Compare the published stage rates for the selected year.

**Limitation** — Stage rates describe different education cohorts. 2025–26 source coverage varies.

**Sources** — [Sdca1c773e913](https://api.udiseplus.gov.in/udise-fms/api/fileUpload/getDocument/dcf2021/UDISE_Report_2025_26_Existing_Structure.pdf).

### Q3. How widely did secondary dropout rates vary between reporting states and UTs?

**Objective** — Identify the spread and endpoints among reporting jurisdictions.

**Dataset, years and scope** — `app_dropout.csv` · 2025-26 · All Managements · n = 36

**Preparation** — Keep Secondary, Total, All Categories and exclude the flagged pre-merger UTs. Rank observed rates.

**Visualization** — [Horizontal ranked bars](docs/figures/Q03.html)

**Observation** — 36 jurisdictions reported rates. The median was 8.7%.

**Answer** — Rates spanned 16.8 pp, from Chandigarh (1.3%) to Karnataka (18.1%).

**Interpretation** — This is the observed range among the jurisdictions with available data.

**Limitation** — The ranking can change as coverage changes. It is neither a school ranking nor population-weighted.

**Sources** — [Sdca1c773e913](https://api.udiseplus.gov.in/udise-fms/api/fileUpload/getDocument/dcf2021/UDISE_Report_2025_26_Existing_Structure.pdf).

### Q4. How did secondary dropout differ between boys and girls across matched jurisdictions?

**Objective** — Compare within-jurisdiction gender differences.

**Dataset, years and scope** — `app_dropout.csv` · 2025-26 · All Managements · n = 36

**Preparation** — Pivot Boys and Girls by jurisdiction and keep complete same-year, All Categories pairs.

**Visualization** — [Diverging horizontal bars](docs/figures/Q04.html)

**Observation** — 36 paired jurisdictions. Boys was higher in 34, Girls was higher in 2, and 0 tied. Median paired gap (Boys minus Girls) was +2.40 pp. Paired Wilcoxon p = 1.93e-06 (two-sided).

**Answer** — Boys had the higher reported rate in 34 of 36 matched jurisdictions.

**Interpretation** — This is a matched comparison among the jurisdictions shown.

**Limitation** — Matched jurisdictions are weighted equally. The test is exploratory and jurisdiction-level.

**Sources** — [Sdca1c773e913](https://api.udiseplus.gov.in/udise-fms/api/fileUpload/getDocument/dcf2021/UDISE_Report_2025_26_Existing_Structure.pdf).

### Q5. At which reported stage was national retention lowest?

**Objective** — Compare the reported national cumulative retention rates.

**Dataset, years and scope** — `app_national_retention.csv` · 2025-26 · All Managements · n = 4

**Preparation** — Keep the four named retention stages and require a complete national Total and All Categories slice.

**Visualization** — [Ordered bars](docs/figures/Q05.html)

**Observation** — Primary 91.1%, Elementary 83.7%, Secondary 69.8%, Higher Secondary 51.9%.

**Answer** — Higher Secondary recorded the lowest rate at 51.9%.

**Interpretation** — Compare the published stage rates for the selected year.

**Limitation** — These are published cumulative stage rates. The difference is not the observed loss of one tracked cohort.

**Sources** — [Sc929e212ed3d](https://api.udiseplus.gov.in/udise-fms/api/fileUpload/getDocument/dcf2021/UDISE_Report_2025_26_Existing_Structure.pdf).

### Q6. Which transition had the lowest median progression rate across comparable jurisdictions?

**Objective** — Locate the lowest median among the three standard transitions.

**Dataset, years and scope** — `app_transition.csv` · 2025-26 · All Managements · n = 36

**Preparation** — Use Total and All Categories. Keep the same complete reporting jurisdictions across the three transitions.

**Visualization** — [Grouped box plots](docs/figures/Q06.html)

**Observation** — 36 jurisdictions with all three rates. Medians: Primary to Upper Primary 97.00%, Upper Primary to Secondary 92.50%, Secondary to Higher Secondary 80.90%.

**Answer** — Secondary to Higher Secondary had the lowest median, 80.90%.

**Interpretation** — The boxes summarise the distribution across the same jurisdictions for each transition.

**Limitation** — Medians are unweighted. Progression rates cannot be interpreted as complements of dropout.

**Sources** — [S90c4b37109cd](https://api.udiseplus.gov.in/udise-fms/api/fileUpload/getDocument/dcf2021/UDISE_Report_2025_26_Existing_Structure.pdf).

### Q7. How was multidimensional poverty associated with state-level secondary dropout?

**Objective** — Measure the association of NFHS-5 headcount with secondary dropout.

**Dataset, years and scope** — `app_dropout.csv + app_mpi.csv` · 2020-21 dropout · NFHS-5 (2019–21) · All Managements · n = 36

**Preparation** — Match 2020–21 Total secondary dropout to one NFHS-5 overall headcount per jurisdiction. Use Spearman and descriptive OLS.

**Visualization** — [Scatter with linear fit](docs/figures/Q07.html)

**Observation** — 36 matched jurisdictions. Spearman ρ = 0.663, p = 1.05e-05. OLS slope +0.512 pp per unit; R² = 0.287.

**Answer** — The observed association was positive. The rank test reached the 5% threshold.

**Interpretation** — Read the scatter as a jurisdiction-level descriptive association.

**Limitation** — Ecological observational comparison. Neither correlation nor the fitted line establishes causation.

**Sources** — [Sa79fc17631ed](https://dashboard.udiseplus.gov.in/udiseplus-archive/assets/images/pdf/UDISE%2B2020_21_Booklet.pdf), [Sfa4803261f4b](https://www.niti.gov.in/sites/default/files/2023-08/India-National-Multidimentional-Poverty-Index-2023.pdf), [S933df9bf28f3](https://rbi.org.in/Scripts/PublicationsView.aspx?id=23459).

### Q8. How was pupil–teacher ratio associated with secondary dropout in the latest matched year?

**Objective** — Measure the association between staffing ratios and secondary dropout.

**Dataset, years and scope** — `app_dropout.csv + app_ptr.csv` · 2025-26 · All Managements · n = 36

**Preparation** — Match 2025–26 Secondary All PTR and Total secondary dropout by jurisdiction. Use Spearman and descriptive OLS.

**Visualization** — [Scatter with linear fit](docs/figures/Q08.html)

**Observation** — 36 matched jurisdictions. Spearman ρ = 0.209, p = 0.221. OLS slope +0.111 pp per unit; R² = 0.026.

**Answer** — The observed association was positive. The rank test did not reach the 5% threshold.

**Interpretation** — Read the scatter as a jurisdiction-level descriptive association.

**Limitation** — Coverage varies in 2025–26. The association cannot quantify the effect of hiring teachers.

**Sources** — [Sdca1c773e913](https://api.udiseplus.gov.in/udise-fms/api/fileUpload/getDocument/dcf2021/UDISE_Report_2025_26_Existing_Structure.pdf), [S40aff9805aae](https://api.udiseplus.gov.in/udise-fms/api/fileUpload/getDocument/dcf2021/UDISE_Report_2025_26_Existing_Structure.pdf).

### Q9. How did secondary dropout differ between SC and ST in jurisdictions reporting both?

**Objective** — Compare paired SC and ST rates within jurisdictions.

**Dataset, years and scope** — `app_dropout.csv` · 2024-25 · All Managements · n = 36

**Preparation** — Use 2024–25 Secondary rows with gender Not specified. Pair SC and ST within jurisdiction.

**Visualization** — [Paired comparison scatter](docs/figures/Q09.html)

**Observation** — 36 paired jurisdictions. ST was higher in 20, SC was higher in 16, and 0 tied. Median paired gap (ST minus SC) was +1.70 pp. Paired Wilcoxon p = 0.428 (one-sided ST > SC).

**Answer** — ST had the higher reported rate in 20 of 36 matched jurisdictions. The paired test does not establish a higher ST rate at the 5% level.

**Interpretation** — This is a matched comparison among the jurisdictions shown.

**Limitation** — A directly comparable OBC series is unavailable. The comparison is descriptive at jurisdiction level.

**Sources** — [S364b4b306fe1](https://www.dsel-education.gov.in/static/uploads/2026/05/4f72de015d7fe9e82976773434d7136f.pdf), [S1b9eb9b02392](https://www.dsel-education.gov.in/static/uploads/2026/05/4f72de015d7fe9e82976773434d7136f.pdf).

### Q10. How did Government-school primary and secondary dropout differ in the Lok Sabha Q2444 series?

**Objective** — Make a direct Government-school comparison within one publication.

**Dataset, years and scope** — `app_dropout.csv · Lok Sabha Q2444` · 2020-21 · Government · n = 35

**Preparation** — Use only Q2444 and its source labels Not specified for gender and social group. Pair Primary and Secondary by jurisdiction.

**Visualization** — [Grouped paired bars](docs/figures/Q10.html)

**Observation** — 35 paired jurisdictions. Secondary was higher in 29, Primary was higher in 3, and 3 tied. Median paired gap (Secondary minus Primary) was +9.10 pp.

**Answer** — Secondary had the higher reported rate in 29 of 35 matched jurisdictions.

**Interpretation** — This is a matched comparison among the jurisdictions shown.

**Limitation** — Gender and social groups are unspecified. The source does not establish a matched Government-versus-all-school comparison.

**Sources** — [S7b35bdc262af](https://www.sansad.in/getFile/loksabhaquestions/annex/179/AU2444.pdf?source=pqals).
