# Public School Dropout and Retention Rates in India

## Research questions and answers

These are the default dashboard slices. Jurisdiction summaries are unweighted unless stated otherwise.

### Q1. How did national secondary dropout evolve within comparable reporting periods?

**Objective** — Separate changes in the published series from changes in reporting methods.

**Dataset, years and scope** — `app_national_rates.csv` · 2019-20 to 2025-26 · All Managements · n = 7

**Preparation** — Select national Secondary rates for Total gender and All Categories. Split by reporting series.

**Visualization** — [Segmented trend](docs/figures/Q01.html)

**Observation** — 2019-20 to 2021-22: 16.1% to 12.6% (-3.5 pp). 2022-23 to 2024-25: 16.4% to 11.5% (-4.9 pp). 2025–26 extract: 9.5%.

**Answer** — Secondary dropout fell between the comparable endpoints in both reporting series.

**Interpretation** — The early student-wise series fell sharply and then rose before the end of the benchmark window.

**Limitation** — The 2022–23 boundary is not comparable. The 2025–26 endpoint is shown separately because extract coverage varies.

**Sources** — [S21469447e25e](https://dashboard.udiseplus.gov.in/udiseplus-archive/assets/images/pdf/UDISE%2B2019_20_Booklet.pdf), [Sa79fc17631ed](https://dashboard.udiseplus.gov.in/udiseplus-archive/assets/images/pdf/UDISE%2B2020_21_Booklet.pdf), [Sdd40eaf91667](https://dashboard.udiseplus.gov.in/udiseplus-archive/assets/images/pdf/UDISE%2B2021_22_Booklet.pdf), [S6aede9d7dd3b](https://dashboard.udiseplus.gov.in/report-new-v.6-demo2025/static/media/UDISE%2B2022_23_Booklet_existing.d209e7c7516d77939da9.pdf), [Sc8ba78146341](https://dashboard.udiseplus.gov.in/report-new-v.11-demo2025/static/media/UDISE%2B2023_24_Booklet_nep.f2ab818294eb169c0adc.pdf), [S6aca757c4a79](https://dashboard.udiseplus.gov.in/report-new-v.11-demo2025/static/media/UDISE%2B2024_25_Booklet_existing.118ba29d4773e6372f72.pdf), [Sdca1c773e913](https://api.udiseplus.gov.in/udise-fms/api/fileUpload/getDocument/dcf2021/UDISE_Report_2025_26_Existing_Structure.pdf).

### Q2. How consistently did dropout increase across the three standard stages within states and UTs?

**Objective** — Test whether the national stage pattern also describes individual jurisdictions.

**Dataset, years and scope** — `app_dropout.csv` · 2024-25 · All Managements · n = 36

**Preparation** — Keep Total gender and All Categories. Pair three standard stage rates by jurisdiction and year.

**Visualization** — [Jurisdiction-by-stage heatmap](docs/figures/Q02.html)

**Observation** — Median gap 9.15 pp; middle half 5.62–13.53 pp. Exceptions (ties or reversals): Bihar, Kerala, Rajasthan, Puducherry, Manipur, Telangana.

**Answer** — Dropout strictly increased at both stage boundaries in 30 of 36 jurisdictions.

**Interpretation** — Computed from 36 complete within-jurisdiction profiles.

**Limitation** — Stages represent different cohorts. NEP-only stage bins are excluded.

**Sources** — [S6aca757c4a79](https://dashboard.udiseplus.gov.in/report-new-v.11-demo2025/static/media/UDISE%2B2024_25_Booklet_existing.118ba29d4773e6372f72.pdf).

### Q3. Which jurisdictions had unusually high or low secondary dropout relative to the state distribution?

**Objective** — Separate distributional outliers from ordinary high or low ranks.

**Dataset, years and scope** — `app_dropout.csv` · 2024-25 · All Managements · n = 36

**Preparation** — Use Total and All Categories. Obtain Q1 and Q3, and flag observations outside Tukey's 1.5×IQR fences.

**Visualization** — [Ranked dot plot with IQR and fences](docs/figures/Q03.html)

**Observation** — Median 11.35%; IQR 9.18 pp (6.50%–15.68%). Tukey fences -7.26% and 29.44%.

**Answer** — No jurisdiction crossed either Tukey fence.

**Interpretation** — The extremes were Chandigarh (2.0%) and West Bengal (20.0%). The shaded band is the middle half of jurisdictions.

**Limitation** — The reference is an unweighted distribution of reporting jurisdictions. A flag is descriptive.

**Sources** — [S6aca757c4a79](https://dashboard.udiseplus.gov.in/report-new-v.11-demo2025/static/media/UDISE%2B2024_25_Booklet_existing.118ba29d4773e6372f72.pdf).

### Q4. Which jurisdictions had the largest secondary dropout gender gaps, and in which direction?

**Objective** — Identify jurisdictions where the sign or size of the gap deserves closer examination.

**Dataset, years and scope** — `app_dropout.csv` · 2024-25 · All Managements · n = 36

**Preparation** — Pair Boys and Girls within jurisdiction and year for All Categories. Use boys minus girls.

**Visualization** — [Diverging horizontal bars](docs/figures/Q04.html)

**Observation** — 36 paired jurisdictions. Boys was higher in 35, Girls was higher in 1, and 0 tied. Median paired gap (Boys minus Girls) was +3.15 pp. Paired Wilcoxon p = 3.43e-07 (two-sided).

**Answer** — Boys had the higher reported rate in 35 of 36 matched jurisdictions. Largest boys-minus-girls gap: Chhattisgarh (+7.6 pp).  Lowest: Lakshadweep (-1.8 pp).

**Interpretation** — This is a matched comparison among the jurisdictions shown.

**Limitation** — The paired comparison gives equal weight to jurisdictions. Differences alone cannot explain causes.

**Sources** — [S6aca757c4a79](https://dashboard.udiseplus.gov.in/report-new-v.11-demo2025/static/media/UDISE%2B2024_25_Booklet_existing.118ba29d4773e6372f72.pdf).

### Q5. How did the primary-to-higher-secondary retention gap vary across reporting jurisdictions?

**Objective** — Measure how much published retention profiles vary across education stages.

**Dataset, years and scope** — `app_retention.csv` · 2024-25 · All Managements · n = 36

**Preparation** — Pair published Primary and Higher Secondary rates within jurisdiction, year and scope. Use primary minus higher secondary.

**Visualization** — [Dumbbell chart](docs/figures/Q05.html)

**Observation** — Median gap 36.35 pp; middle half 28.05–46.75 pp.

**Answer** — Gaps ranged from -7.5 pp in Lakshadweep to 62.2 pp in Bihar.

**Interpretation** — Computed from 36 complete within-jurisdiction profiles.

**Limitation** — These are cumulative reported measures for different cohorts. Their gap is not individual attrition.

**Sources** — [S2a67b302a162](https://dashboard.udiseplus.gov.in/report-new-v.11-demo2025/static/media/UDISE%2B2024_25_Booklet_existing.118ba29d4773e6372f72.pdf).

### Q6. Which transition was most often the lowest reported progression point within jurisdictions?

**Objective** — Identify the recurring progression bottleneck and its exceptions.

**Dataset, years and scope** — `app_transition.csv` · 2024-25 · All Managements · n = 36

**Preparation** — Pair all three standard transitions per jurisdiction for Total and All Categories. Count joint minima and report medians.

**Visualization** — [Box plots and jurisdiction minima](docs/figures/Q06.html)

**Observation** — 36 complete jurisdictions; 0 tied minima. Medians: Primary to Upper Primary 96.50%, Upper Primary to Secondary 91.80%, Secondary to Higher Secondary 77.60%.

**Answer** — Secondary to Higher Secondary was lowest in 34 of 36 jurisdictions. Its median was 77.60%.

**Interpretation** — Exceptions to the most common bottleneck: Chandigarh, Delhi. The same jurisdictions enter each stage comparison.

**Limitation** — Ties count for each tied stage. Results are descriptive and unweighted.

**Sources** — [S7ed9a0f56143](https://dashboard.udiseplus.gov.in/report-new-v.11-demo2025/static/media/UDISE%2B2024_25_Booklet_existing.118ba29d4773e6372f72.pdf).

### Q7. To what extent was multidimensional poverty associated with secondary dropout across jurisdictions?

**Objective** — Measure the direction and size of association across jurisdictions.

**Dataset, years and scope** — `app_dropout.csv + app_mpi.csv` · 2020-21 dropout · NFHS-5 (2019–21) · All Managements · n = 36

**Preparation** — Match 2020–21 Total secondary dropout to one NFHS-5 overall headcount per jurisdiction. Compute Spearman and descriptive OLS.

**Visualization** — [Scatter with linear fit](docs/figures/Q07.html)

**Observation** — 36 matched jurisdictions. Spearman ρ = 0.663, p = 1.05e-05. OLS slope +0.512 pp per unit; R² = 0.287.

**Answer** — The observed association was positive. The rank test reached the 5% threshold.

**Interpretation** — Read the scatter as a jurisdiction-level descriptive association.

**Limitation** — This exploratory ecological comparison cannot establish causation or individual risk.

**Sources** — [Sa79fc17631ed](https://dashboard.udiseplus.gov.in/udiseplus-archive/assets/images/pdf/UDISE%2B2020_21_Booklet.pdf), [Sfa4803261f4b](https://www.niti.gov.in/sites/default/files/2023-08/India-National-Multidimentional-Poverty-Index-2023.pdf), [S933df9bf28f3](https://rbi.org.in/Scripts/PublicationsView.aspx?id=23459).

### Q8. Did higher pupil–teacher ratios correspond to higher secondary dropout across jurisdictions?

**Objective** — Quantify the staffing association and check whether the observed direction has statistical support.

**Dataset, years and scope** — `app_dropout.csv + app_ptr.csv` · 2024-25 · All Managements · n = 36

**Preparation** — Pair 2024–25 Secondary All PTR with Total secondary dropout by jurisdiction. Compute Spearman and descriptive OLS.

**Visualization** — [Scatter with linear fit](docs/figures/Q08.html)

**Observation** — 36 matched jurisdictions. Spearman ρ = 0.124, p = 0.472. OLS slope +0.027 pp per unit; R² = 0.001.

**Answer** — The observed association was positive. The rank test did not reach the 5% threshold.

**Interpretation** — Read the scatter as a jurisdiction-level descriptive association.

**Limitation** — Cross-sectional association. Aggregate ratios do not identify individual exposure or staffing effects.

**Sources** — [S6aca757c4a79](https://dashboard.udiseplus.gov.in/report-new-v.11-demo2025/static/media/UDISE%2B2024_25_Booklet_existing.118ba29d4773e6372f72.pdf), [Sea9792fb267e](https://dashboard.udiseplus.gov.in/report-new-v.11-demo2025/static/media/UDISE%2B2024_25_Booklet_existing.118ba29d4773e6372f72.pdf).

### Q9. How consistent was the direction of the SC–ST secondary dropout gap across jurisdictions?

**Objective** — Check whether the observed group difference generalises geographically.

**Dataset, years and scope** — `app_dropout.csv` · 2024-25 · All Managements · n = 36

**Preparation** — Pair 2024–25 Secondary SC and ST rates with gender Not specified. Calculate ST minus SC.

**Visualization** — [Paired comparison scatter](docs/figures/Q09.html)

**Observation** — 36 paired jurisdictions. ST was higher in 20, SC was higher in 16, and 0 tied. Median paired gap (ST minus SC) was +1.70 pp. Paired Wilcoxon p = 0.428 (one-sided ST > SC). IQR of paired gaps: -4.30 to +5.47 pp.

**Answer** — ST had the higher reported rate in 20 of 36 matched jurisdictions. The paired test does not establish a higher ST rate at the 5% level.

**Interpretation** — This is a matched comparison among the jurisdictions shown.

**Limitation** — Comparable OBC data are unavailable. The paired test is exploratory and jurisdiction-level.

**Sources** — [S364b4b306fe1](https://www.dsel-education.gov.in/static/uploads/2026/05/4f72de015d7fe9e82976773434d7136f.pdf), [S1b9eb9b02392](https://www.dsel-education.gov.in/static/uploads/2026/05/4f72de015d7fe9e82976773434d7136f.pdf).

### Q10. Which jurisdictions recorded the largest falls or rises in Government-school secondary dropout?

**Objective** — Compare direction and change using direct Government-school data from a common source.

**Dataset, years and scope** — `app_dropout.csv · Lok Sabha Q2444` · 2019-20 to 2020-21 · Government · n = 33

**Preparation** — Pair 2019–20 and 2020–21 Government secondary rates from Annexure III. Exclude boundary-affected jurisdictions.

**Visualization** — [Diverging year-over-year bars](docs/figures/Q10.html)

**Observation** — 29 fell, 4 rose, 0 were unchanged; median -3.50 pp.

**Answer** — Largest fall: Arunachal Pradesh (-28.4 pp). Largest rise: Meghalaya (+5.3 pp).

**Interpretation** — The comparison uses reported rates from one annexure and holds stage and management fixed.

**Limitation** — The Annexure labels 2018–19 UDISE, so it is excluded. Jammu and Kashmir, Ladakh and the merger-affected UT records are excluded. No causal claim.

**Sources** — [S7b35bdc262af](https://www.sansad.in/getFile/loksabhaquestions/annex/179/AU2444.pdf?source=pqals).
