# Public School Dropout and Retention Rates in India

## Visualization observations

The observations describe source records. Inferences are exploratory and do not establish causation.

### Q1. How did national secondary dropout evolve within comparable reporting periods?

2019-20 to 2025-26 · All Managements · n = 7

2019-20 to 2021-22: 16.1% to 12.6% (-3.5 pp). 2022-23 to 2024-25: 16.4% to 11.5% (-4.9 pp). 2025–26 extract: 9.5%.

Secondary dropout fell between the comparable endpoints in both reporting series.

[Segmented trend](docs/figures/Q01.html)

The 2022–23 boundary is not comparable. The 2025–26 endpoint is shown separately because extract coverage varies.

### Q2. How consistently did dropout increase across the three standard stages within states and UTs?

2024-25 · All Managements · n = 36

Median gap 9.15 pp; middle half 5.62–13.53 pp. Exceptions (ties or reversals): Bihar, Kerala, Rajasthan, Puducherry, Manipur, Telangana.

Dropout strictly increased at both stage boundaries in 30 of 36 jurisdictions.

[Jurisdiction-by-stage heatmap](docs/figures/Q02.html)

Stages represent different cohorts. NEP-only stage bins are excluded.

### Q3. Which jurisdictions had unusually high or low secondary dropout relative to the state distribution?

2024-25 · All Managements · n = 36

Median 11.35%; IQR 9.18 pp (6.50%–15.68%). Tukey fences -7.26% and 29.44%.

No jurisdiction crossed either Tukey fence.

[Ranked dot plot with IQR and fences](docs/figures/Q03.html)

The reference is an unweighted distribution of reporting jurisdictions. A flag is descriptive.

### Q4. Which jurisdictions had the largest secondary dropout gender gaps, and in which direction?

2024-25 · All Managements · n = 36

36 paired jurisdictions. Boys was higher in 35, Girls was higher in 1, and 0 tied. Median paired gap (Boys minus Girls) was +3.15 pp. Paired Wilcoxon p = 3.43e-07 (two-sided).

Boys had the higher reported rate in 35 of 36 matched jurisdictions. Largest boys-minus-girls gap: Chhattisgarh (+7.6 pp).  Lowest: Lakshadweep (-1.8 pp).

[Diverging horizontal bars](docs/figures/Q04.html)

The paired comparison gives equal weight to jurisdictions. Differences alone cannot explain causes.

### Q5. How did the primary-to-higher-secondary retention gap vary across reporting jurisdictions?

2024-25 · All Managements · n = 36

Median gap 36.35 pp; middle half 28.05–46.75 pp.

Gaps ranged from -7.5 pp in Lakshadweep to 62.2 pp in Bihar.

[Dumbbell chart](docs/figures/Q05.html)

These are cumulative reported measures for different cohorts. Their gap is not individual attrition.

### Q6. Which transition was most often the lowest reported progression point within jurisdictions?

2024-25 · All Managements · n = 36

36 complete jurisdictions; 0 tied minima. Medians: Primary to Upper Primary 96.50%, Upper Primary to Secondary 91.80%, Secondary to Higher Secondary 77.60%.

Secondary to Higher Secondary was lowest in 34 of 36 jurisdictions. Its median was 77.60%.

[Box plots and jurisdiction minima](docs/figures/Q06.html)

Ties count for each tied stage. Results are descriptive and unweighted.

### Q7. To what extent was multidimensional poverty associated with secondary dropout across jurisdictions?

2020-21 dropout · NFHS-5 (2019–21) · All Managements · n = 36

36 matched jurisdictions. Spearman ρ = 0.663, p = 1.05e-05. OLS slope +0.512 pp per unit; R² = 0.287.

The observed association was positive. The rank test reached the 5% threshold.

[Scatter with linear fit](docs/figures/Q07.html)

This exploratory ecological comparison cannot establish causation or individual risk.

### Q8. Did higher pupil–teacher ratios correspond to higher secondary dropout across jurisdictions?

2024-25 · All Managements · n = 36

36 matched jurisdictions. Spearman ρ = 0.124, p = 0.472. OLS slope +0.027 pp per unit; R² = 0.001.

The observed association was positive. The rank test did not reach the 5% threshold.

[Scatter with linear fit](docs/figures/Q08.html)

Cross-sectional association. Aggregate ratios do not identify individual exposure or staffing effects.

### Q9. How consistent was the direction of the SC–ST secondary dropout gap across jurisdictions?

2024-25 · All Managements · n = 36

36 paired jurisdictions. ST was higher in 20, SC was higher in 16, and 0 tied. Median paired gap (ST minus SC) was +1.70 pp. Paired Wilcoxon p = 0.428 (one-sided ST > SC). IQR of paired gaps: -4.30 to +5.47 pp.

ST had the higher reported rate in 20 of 36 matched jurisdictions. The paired test does not establish a higher ST rate at the 5% level.

[Paired comparison scatter](docs/figures/Q09.html)

Comparable OBC data are unavailable. The paired test is exploratory and jurisdiction-level.

### Q10. Which jurisdictions recorded the largest falls or rises in Government-school secondary dropout?

2019-20 to 2020-21 · Government · n = 33

29 fell, 4 rose, 0 were unchanged; median -3.50 pp.

Largest fall: Arunachal Pradesh (-28.4 pp). Largest rise: Meghalaya (+5.3 pp).

[Diverging year-over-year bars](docs/figures/Q10.html)

The Annexure labels 2018–19 UDISE, so it is excluded. Jammu and Kashmir, Ladakh and the merger-affected UT records are excluded. No causal claim.
