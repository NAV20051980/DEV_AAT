# Value Verification Report

This document records the read-only audit of suspicious values across the app-ready datasets.

## 1. Dropout Values > 40% in `data/app/app_dropout.csv`

A total of **9 rows** exhibit dropout rates exceeding 40% (ranging from 40.80% to 96.00%):

| State | Year | Level | Gender | Social Category | Management | Value (%) | Source ID |
| :--- | :--- | :--- | :--- | :--- | :--- | ---: | :--- |
| Andaman and Nicobar Islands | 2019-20 | Upper Primary | Not specified | SC | All Managements | 96.00 | `Sb2d9e9d74d3f` |
| Arunachal Pradesh | 2020-21 | Secondary | Not specified | SC | All Managements | 64.12 | `Sb2d9e9d74d3f` |
| Mizoram | 2020-21 | Secondary | Not specified | SC | All Managements | 49.87 | `Sb2d9e9d74d3f` |
| Mizoram | 2024-25 | Primary | Not specified | SC | All Managements | 49.00 | `S364b4b306fe1` |
| Meghalaya | 2019-20 | Secondary | Not specified | SC | All Managements | 45.20 | `Sb2d9e9d74d3f` |
| Mizoram | 2024-25 | Upper Primary | Not specified | SC | All Managements | 45.20 | `S364b4b306fe1` |
| Nagaland | 2020-21 | Secondary | Not specified | SC | All Managements | 44.94 | `Sb2d9e9d74d3f` |
| Jammu and Kashmir | 2019-20 | Secondary | Not specified | ST | All Managements | 43.28 | `Sc3dc6b948116` |
| Meghalaya | 2020-21 | Secondary | Not specified | SC | All Managements | 40.80 | `Sb2d9e9d74d3f` |

### Source Audit and Findings for High Dropout Values

Each row was cross-checked against the raw extraction table in `data/raw_small/dropout_clean.csv` and the original Parliamentary Q&A source documents in `source_registry.csv`:

1. **Andaman and Nicobar Islands (2019-20, Upper Primary, SC: 96.00%)**:
   - *Source ID:* `Sb2d9e9d74d3f` (Rajya Sabha Question No. 23 Annexure, table `RSQ23_SC_statewise_2019-20_to_2021-22.csv`, page 6).
   - *Original Header:* `2019-20 Upper Primary`, *Unit:* `percent`, *Raw Value:* `96.00`.
   - *Finding:* In Andaman & Nicobar Islands, Scheduled Castes are not officially notified/indigenous; the enrolled SC cohort comprises only a tiny group of migrant families. A departure of 1–2 students mathematically results in an extreme rate (96%). This is a published percentage, not a raw count.
2. **Arunachal Pradesh (2020-21, Secondary, SC: 64.12%)**:
   - *Source ID:* `Sb2d9e9d74d3f` (Rajya Sabha Question No. 23).
   - *Original Header:* `2020-21 Secondary`, *Unit:* `percent`, *Raw Value:* `64.12`.
   - *Finding:* Arunachal Pradesh has an extremely small Scheduled Caste population (< 0.5% of population), causing high statistical variance due to tiny cohort denominators. It is an authentic published rate.
3. **Meghalaya, Mizoram, Nagaland (2019-20, 2020-21, 2024-25, SC: 40.80% – 49.87%)**:
   - *Source IDs:* `Sb2d9e9d74d3f` (RSQ 23) and `S364b4b306fe1` (Rajya Sabha Question No. 1131 Part C).
   - *Original Headers:* `2019-20 Secondary`, `2020-21 Secondary`, `2024-25 Primary`, `2024-25 Upper Primary`.
   - *Unit:* `percent`.
   - *Finding:* Tribal-majority Northeast states have negligible SC student cohorts. When denominator cohorts are small, percentage dropout rates fluctuate wildly. These are genuine government-published dropout rates, not counts.
4. **Jammu and Kashmir (2019-20, Secondary, ST: 43.28%)**:
   - *Source ID:* `Sc3dc6b948116` (Rajya Sabha Question No. 23, table `RSQ23_ST_statewise_2019-20_to_2021-22.csv`, page 7).
   - *Original Header:* `2019-20 Secondary`, *Unit:* `percent`, *Raw Value:* `43.28`.
   - *Finding:* High secondary dropout among nomadic Gujjar-Bakarwal Scheduled Tribe populations in J&K is well-documented in government surveys. This is an authentic published dropout rate.

**Conclusion for 1a:** All 9 high values represent **real, published dropout rates** reflecting small-population denominator volatility or documented regional educational hurdles. None are misread student/school counts. They should remain in the dataset without modification.

## 2. Pupil-Teacher Ratio (PTR) Zero Values in `data/app/app_ptr.csv`

There are **3,234 rows** with `value == 0` out of 10,546 total rows in `app_ptr.csv`.

### Zero Count Breakdown by Academic Year and Educational Stage

| Level | 2019-20 | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | 2025-26 | All |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Higher Secondary | 208 | 197 | 200 | 197 | 196 | 203 | 199 | 1400 |
| Overall | 208 | 197 | 200 | 197 | 196 | 203 | 388 | 1589 |
| Pre-Primary | 3 | 3 | 3 | 2 | 2 | 2 | 196 | 211 |
| Primary | 3 | 3 | 3 | 2 | 2 | 4 | 4 | 21 |
| Secondary | 1 | 1 | 0 | 1 | 0 | 6 | 0 | 9 |
| Upper Primary | 1 | 1 | 0 | 0 | 0 | 2 | 0 | 4 |
| All | 424 | 402 | 406 | 399 | 396 | 420 | 787 | 3234 |

### Source Audit and Findings for PTR Zeros

1. **All Managements vs Government Breakdown**:
   - `ptr_clean.csv` (All Managements): **0 zero rows** (minimum PTR across India is 3.0 in Ladakh, mean is 17.4).
   - `government_ptr_clean.csv` (Government): **All 3,234 zero rows** originate exclusively from this file.
2. **Origin in Raw API Export**:
   - These rows originate from the UDISE+ Public API (`raw_tables_v8/udise_public_api/ptr_govt.csv`).
   - The API returns `0.0` for school types or management tiers that do not exist in a given territory (e.g. Higher Secondary sections in Primary-only Local Body schools, or Pre-Primary in Tribal Welfare departments where Pre-Primary education is handled by Anganwadis under WCD).
   - Furthermore, `ptrTotal` in the API export was populated with `0.0` across 200+ instances where sub-stages were unaggregated.
3. **Statistical Validity**:
   - A Pupil-Teacher Ratio of 0.0 is physically impossible for an operating school system (it implies 0 pupils per teacher, or zero teachers/students).
   - These zeros are **placeholders for missing, non-existent, or uncalculated data**.

**Conclusion for 1b:** The 3,234 zeros in `app_ptr.csv` are placeholders for non-reported or inapplicable data. In Task 2c, they must be set to `NaN` so that state averages and time series are not artificially distorted.

## 3. National Indicators and Value Ranges in `data/app/app_national.csv`

The `app_national.csv` dataset contains **1106 distinct (indicator, unit) pairs** across 4,316 rows:

### Units Breakdown Summary

- **`schools`**: 1,760 rows
- **`percent`**: 1,339 rows
- **`students`**: 1,171 rows
- **`ratio`**: 28 rows
- **`index`**: 8 rows
- **`books`**: 5 rows
- **`per school ratio`**: 5 rows

### Key Indicator Groups & Ranges

| Indicator Family | Unit | Sample Value Range | Classification |
| :--- | :--- | :--- | :--- |
| `dropout_rate` | `percent` | 0.00% to 24.18% | **Rate** |
| `retention_rate` | `percent` | 40.00% to 98.40% | **Rate** |
| `transition_rate` | `percent` | 69.50% to 98.50% | **Rate** |
| `survey_enrolment_distribution` | `percent` | 0.10% to 71.00% | **Rate** |
| `percentage :: Percentage of schools having...` | `percent` | 13.00% to 92.95% | **Rate** |
| `pupil_teacher_ratio` | `ratio` | 14.70 to 32.80 | **Rate** |
| `per school ratio` | `per school ratio` | 109.00 to 118.00 | **Rate** |
| `mpi` / `headcount_ratio` | `index` / `percent` | 0.03 to 14.96 | **Rate** |
| `enrolment_count` | `students` | 484,292 to 265,235,830 | **Count** |
| `school_count` | `schools` | 4,743 to 1,509,136 | **Count** |
| `library_book_count` | `books` | 2,217,992 to 2,425,781 | **Count** |

The maximum value in the file (`1,277,899,944`) corresponds to cumulative student enrolment sums across multi-year/multi-stage filters. Separating rates from counts via `value_type` is essential.

