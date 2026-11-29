# Data Audit Summary

This document summarizes the comprehensive read-only audit of all 59 CSV files across `data/raw_small/` (53 files) and `data/big/` (6 files), covering project scope, schema validation, duplicate detection, coverage analysis, and usability for the Streamlit dashboard.

---

## 1. Usability Assessment of All Files

| File Name | Location | Size (MB) | Rows | What It Contains | Usable for Dashboard | Reason |
| :--- | :--- | :---: | :---: | :--- | :---: | :--- |
| **`dropout_clean.csv`** | `raw_small/` | 2.88 | 5,007 | Dropout rates & counts across all management types (All, Govt, Govt Aided, Private Unaided), 2018-19 to 2025-26 | **Yes** | Primary source for dropout analysis; complete management breakdown. |
| **`all_school_dropout_clean.csv`** | `raw_small/` | 2.12 | 3,832 | Dropout rates & counts for all managements combined, 2019-20 to 2025-26 | **Yes** | Clean subset of `dropout_clean.csv` for overall school dropout rate. |
| **`government_dropout_clean.csv`** | `raw_small/` | 0.35 | 539 | Dropout rates for government schools, 2018-19 to 2024-25 | **Caution** | State-level data only exists for 2018-19 to 2020-21; 2021-22+ only has national aggregate. Lacks gender breakdown. |
| **`retention_clean.csv`** | `raw_small/` | 1.69 | 2,722 | School retention rates across states & educational stages, 2016-17 to 2025-26 | **Yes** | Primary source for retention rate analysis; covers Primary through Higher Secondary. |
| **`all_school_retention_clean.csv`** | `raw_small/` | 1.69 | 2,717 | Retention rates for all schools combined, 2016-17 to 2025-26 | **Yes** | Virtually identical to `retention_clean.csv` (omits only 5 govt rows). |
| **`government_retention_clean.csv`** | `raw_small/` | 0.004 | 5 | Government school retention rates (2016-17 to 2020-21) | **No** | Only 5 rows total, All India aggregate only; cannot be used for state analysis. |
| **`transition_clean.csv`** | `raw_small/` | 1.44 | 2,277 | Transition rates between educational stages, 2019-20 to 2025-26 | **Yes** | Primary transition dataset; covers Primary->Upper Primary, Upper Primary->Secondary, Secondary->Higher Secondary. |
| **`all_school_transition_clean.csv`** | `raw_small/` | 1.44 | 2,277 | Transition rates for all schools combined | **Yes** | Byte-for-byte identical to `transition_clean.csv`. |
| **`government_transition_clean.csv`** | `raw_small/` | 0.001 | 0 | Government transition rates | **No** | Empty file (0 data rows, header only). |
| **`ptr_clean.csv`** | `raw_small/` | 9.65 | 16,342 | Pupil-Teacher Ratio (PTR) by state, level, and year (2019-20 to 2025-26) | **Yes** | Key educational quality covariate to correlate against dropout/retention. |
| **`government_ptr_clean.csv`** | `raw_small/` | 5.62 | 9,534 | Pupil-Teacher Ratio specifically in government schools | **Yes** | High-utility covariate for analyzing government school capacity. |
| **`management_clean.csv`** | `raw_small/` | 11.04 | 15,967 | School counts categorized by management type across states & stages | **Yes** | Context metric providing school distribution denominators. |
| **`mpi_state_clean.csv`** | `raw_small/` | 0.47 | 864 | Multidimensional Poverty Index (headcount ratio & intensity) by state | **Yes** | Critical socio-economic external covariate to explain state variations. |
| **`india_rows.csv`** | `raw_small/` | 3.01 | 4,316 | National (All-India) aggregate rows extracted across indicators | **Yes** | Ideal for national benchmark cards, average trendlines, and reference baselines. |
| **`monetary_poverty_clean.csv`** | `raw_small/` | 0.001 | 0 | Monetary poverty indicators | **No** | Empty file (0 data rows, header only). |
| **`enrolment_clean.csv`** | `big/` | 6,487.34 | 11,664,427 | Granular school enrolment counts by state, district, gender, social category | **No (Direct)** | 6.5 GB; loading whole crashes Streamlit. Must pre-aggregate into `data/app/`. |
| **`government_enrolment_clean.csv`** | `big/` | 4,886.43 | 8,782,362 | Government school enrolment counts | **No (Direct)** | 4.9 GB; must pre-aggregate into `data/app/` if needed. |
| **`rural_urban_clean.csv`** | `big/` | 7,440.19 | 13,334,814 | Rural vs Urban disaggregated educational metrics | **No (Direct)** | 7.4 GB; must pre-aggregate into `data/app/` if needed. |
| **`infrastructure_clean.csv`** | `big/` | 1,041.45 | 1,794,223 | School infrastructure metrics (electricity, water, toilets, computers) | **No (Direct)** | 1.04 GB; must pre-aggregate into `data/app/` if needed. |
| **`government_infrastructure_clean.csv`** | `big/` | 493.22 | 859,379 | Government school infrastructure metrics | **No (Direct)** | 493 MB; must pre-aggregate into `data/app/` if needed. |
| **`quarantined_records.csv`** | `big/inherited_phase2/` | 537.41 | 449,391 | Records rejected/quarantined during upstream cleaning | **No** | Quality assurance quarantine log; not consumer data. |
| **`duplicate_records_log.csv`** | `raw_small/` | 46.68 | 256,346 | Upstream log of duplicate records flagged/deduplicated | **No** | Pipeline audit artifact; not dashboard data. |
| **`cleaned_data_coverage_matrix.csv`** | `raw_small/` | 1.33 | 2,984 | Coverage matrix across source indicators and editions | **No** | Audit/metadata file. |
| **`input_archive_validation.csv`** | `raw_small/` | 0.62 | 4,445 | Validation log for input archive sources | **No** | Audit/metadata file. |
| **`source_spot_checks.csv`** | `raw_small/` | 2.76 | 10,617 | Spot check records for raw vs cleaned sources | **No** | Audit/metadata file. |
| **`source_cleaning_summary.csv`** | `raw_small/` | 0.26 | 647 | Summary of cleaning operations per source | **No** | Audit/metadata file. |
| **`source_registry.csv`** | `raw_small/` | 0.26 | 647 | Registry of original data sources and editions | **No** | Audit/metadata file. |
| **`missing_value_report.csv`** | `raw_small/` | 0.19 | 1,811 | Upstream audit of missing value distributions | **No** | Audit/metadata file. |
| **`source_capture_selection.csv`** | `raw_small/` | 0.19 | 1,115 | Source table capture decisions | **No** | Audit/metadata file. |
| **`logical_table_cleaning_status.csv`**| `raw_small/` | 0.17 | 637 | Execution status of table cleaning rules | **No** | Audit/metadata file. |
| **`numeric_conversion_log.csv`** | `raw_small/` | 0.17 | 2,259 | Log of numeric type conversions and sanitizations | **No** | Audit/metadata file. |
| **`source_check_page_reference_corrections.csv`** | `raw_small/` | 0.07 | 216 | Page reference verification log | **No** | Audit/metadata file. |
| **`source_row_coverage_checks.csv`** | `raw_small/` | 0.03 | 394 | Row count verification between raw and clean | **No** | Audit/metadata file. |
| **`initial_unmapped_source_rows_109.csv`** | `raw_small/` | 0.03 | 109 | Investigation log of 109 unmapped source rows | **No** | Audit/metadata file. |
| **`methodology_and_edition_source_evidence.csv`** | `raw_small/` | 0.02 | 45 | Source methodology documentation checks | **No** | Audit/metadata file. |
| **`state_name_mapping.csv`** | `raw_small/` | 0.02 | 110 | Canonical state and UT name standardization mapping | **Lookup Only** | Useful lookup dictionary for state name normalization. |
| **`education_level_mapping.csv`** | `raw_small/` | 0.02 | 158 | Canonical educational stage mapping | **Lookup Only** | Useful lookup dictionary for stage normalization. |
| **`source_processing_counts.csv`** | `raw_small/` | 0.02 | 647 | Processing counts per source document | **No** | Audit/metadata file. |
| **`api_year_filter_checks.csv`** | `raw_small/` | 0.02 | 229 | Verification log for API year filters | **No** | Audit/metadata file. |
| **`cleaning_summary.csv`** | `raw_small/` | 0.02 | 20 | High-level summary of clean logical tables | **No** | Audit/metadata file. |
| **`source_confirmed_range_exceptions.csv`** | `raw_small/` | 0.02 | 96 | Confirmed statistical outliers and exceptions | **No** | Audit/metadata file. |
| **`api_source_equality_checks.csv`**| `raw_small/` | 0.02 | 229 | Equivalence checks between portal and API data | **No** | Audit/metadata file. |
| **`FRESH_ORIGINAL_SOURCE_CHECKS.csv`**| `raw_small/` | 0.01 | 105 | Consistency audit against original PDF/Portal exports | **No** | Audit/metadata file. |
| **`FINAL_DATASET_QA.csv`** | `raw_small/` | 0.01 | 20 | Quality assurance scorecard for final output tables | **No** | Audit/metadata file. |
| **`FILE_MANIFEST.csv`** | `raw_small/` | 0.01 | 84 | Manifest of input and output files from phase 2 | **No** | Audit/metadata file. |
| **`management_category_mapping.csv`** | `raw_small/` | 0.007 | 59 | Canonical school management type mapping | **Lookup Only** | Useful reference for management groups. |
| **`source_conflict_register.csv`** | `raw_small/` | 0.006 | 33 | Register of resolved conflicts between data releases | **No** | Audit/metadata file. |
| **`CURRENT_DATA_DICTIONARY.csv`** | `raw_small/` | 0.005 | 43 | Data dictionary for 42-column standardized schema | **Documentation** | Reference dictionary for schema columns. |
| **`data_dictionary.csv`** | `raw_small/` | 0.004 | 42 | Legacy data dictionary from phase 2 | **Documentation** | Reference dictionary. |
| **`cleaned_dataset_scope_register.csv`** | `raw_small/` | 0.004 | 20 | Scope definitions for clean logical datasets | **No** | Audit/metadata file. |
| **`quarantined_records_summary.csv`** | `raw_small/` | 0.003 | 15 | Summary breakdown of quarantined observations | **No** | Audit/metadata file. |
| **`FINAL_CLEANING_SCORECARD.csv`** | `raw_small/` | 0.002 | 9 | Evaluation scorecard from phase 2 cleaning | **No** | Audit/metadata file. |
| **`lightweight_consistency_checks.csv`** | `raw_small/` | 0.002 | 68 | Lightweight spot checks on summary totals | **No** | Audit/metadata file. |
| **`targeted_reexport_log.csv`** | `raw_small/` | 0.002 | 20 | Log of re-exported source slices | **No** | Audit/metadata file. |
| **`CORRECTION_LOG.csv`** | `raw_small/` | 0.001 | 5 | Log of manual corrections applied upstream | **No** | Audit/metadata file. |
| **`dataset_qa_checks.csv`** | `raw_small/` | 0.001 | 20 | Dataset-level sanity checks | **No** | Audit/metadata file. |
| **`student_population_code_mapping.csv`** | `raw_small/` | 0.001 | 5 | Social and gender population code mapping | **Lookup Only** | Reference dictionary. |
| **`POST_CORRECTION_METADATA_QA.csv`** | `raw_small/` | 0.0003 | 6 | Final verification of metadata fixes | **No** | Audit/metadata file. |
| **`unmapped_source_rows.csv`** | `raw_small/` | 0.00002 | 0 | Unmapped rows log | **No** | Empty file (0 data rows). |

---

## 2. Duplicate Files & Empty Files Identified

### Duplicate File Groups (Identical SHA-256 Hash)
1. **Transition Clean Redundancy:**
   - `data/raw_small/all_school_transition_clean.csv`
   - `data/raw_small/transition_clean.csv`
   - **SHA-256:** `0de4f32a76f2d24279c882898c6d482d8d80f8373b544d673da4702ba060938f`
   - **Details:** Both files are 100% byte-for-byte identical (2,277 rows, 42 columns).

2. **Empty Header Duplication:**
   - `data/raw_small/government_transition_clean.csv`
   - `data/raw_small/monetary_poverty_clean.csv`
   - **SHA-256:** `6bd76231d68370125dbec6a66dc9fef20b7bc9bdf934f07e59d2a6a165181775`
   - **Details:** Both files contain identical 42-column standard headers with zero data rows.

### Files Containing Only Headers (0 Data Rows)
1. `data/raw_small/government_transition_clean.csv` (0 rows)
2. `data/raw_small/monetary_poverty_clean.csv` (0 rows)
3. `data/raw_small/unmapped_source_rows.csv` (0 rows)

---

## 3. Core Metric Granularity Analysis (Dropout, Retention, Transition)

| Indicator File | Academic Years Covered | State Count by Year | Levels Covered | Genders Covered | Social Categories Covered | Rows with Missing Values |
| :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| **`all_school_dropout_clean.csv`** | 2019-20 to 2025-26 (7 yrs) | 2019-20: 38<br>2020-21: 37<br>2021-22: 37<br>2022-23 to 2025-26: 36 | Primary, Upper Primary, Secondary | Boys, Girls, Total, Not specified | All Categories, SC, ST, Not specified | 4 rows with blank `value`; all rows have metadata blanks |
| **`government_dropout_clean.csv`** | 2018-19 to 2024-25 (7 yrs) | 2018-19 to 2020-21: 37<br>2021-22 to 2024-25: **1 (All India only)** | Primary, Secondary *(Upper Primary absent)* | Not specified *(No Boys/Girls breakdown)* | SC, ST, Not specified *(All Categories absent)* | 5 rows with blank `value`; all rows have metadata blanks |
| **`dropout_clean.csv`** *(Unified)* | 2018-19 to 2025-26 (8 yrs) | 2018-19: 37<br>2019-20: 38<br>2020-21: 38<br>2021-22: 37<br>2022-23 to 2025-26: 36 | Primary, Upper Primary, Secondary | Boys, Girls, Total, Not specified | All Categories, SC, ST, Not specified | 9 rows with blank `value`; all rows have metadata blanks |
| **`all_school_retention_clean.csv`** | 2016-17 to 2025-26 (10 yrs) | 2016-17 to 2018-19: **1 (All India only)**<br>2019-20: 37<br>2020-21 to 2025-26: 36 | Primary, Elementary, Secondary, Higher Secondary | Boys, Girls, Total, Not specified | All Categories, Not specified *(SC/ST absent)* | 27 rows with blank `value`; all rows have metadata blanks |
| **`government_retention_clean.csv`** | 2016-17 to 2020-21 (5 yrs) | **1 (All India only)** for all 5 years | Secondary only | Not specified | Not specified | 0 rows with blank `value` (5 rows total in file) |
| **`retention_clean.csv`** *(Unified)* | 2016-17 to 2025-26 (10 yrs) | Same as all_school (plus 5 national govt rows) | Primary, Elementary, Secondary, Higher Secondary | Boys, Girls, Total, Not specified | All Categories, Not specified | 27 rows with blank `value`; all rows have metadata blanks |
| **`all_school_transition_clean.csv`** / **`transition_clean.csv`** | 2019-20 to 2025-26 (7 yrs) | 2019-20: 37<br>2020-21 to 2025-26: 36 | Primary -> Upper Primary<br>Upper Primary -> Secondary<br>Secondary -> Higher Secondary | Boys, Girls, Total | All Categories *(SC/ST absent)* | 9 rows with blank `value`; all rows have metadata blanks |
| **`government_transition_clean.csv`** | None | 0 (Empty) | None | None | None | 0 rows |

---

## 4. Problems and Data Anomalies Identified

1. **Severe Temporal Collapse in Government Metrics:**
   - `government_dropout_clean.csv` drops from 37 states to just **1 state** (national aggregate) starting in 2021-22.
   - `government_retention_clean.csv` has **only 5 rows in total**, providing zero state-level data.
   - `government_transition_clean.csv` has **0 rows**.
   - *Impact on dashboard:* Direct cross-state comparisons between Government and All-School systems are only possible for 2018-19 through 2020-21 in dropout, and not possible for retention or transition without proxy indicators (such as Government PTR or Enrolment from `data/big/`).

2. **Demographic / Disaggregation Asymmetries:**
   - **Dropout:** Has gender (`Boys`, `Girls`, `Total`) and social category (`SC`, `ST`, `All Categories`).
   - **Retention:** Has gender (`Boys`, `Girls`, `Total`), but **no social category breakdown** (only `All Categories`).
   - **Transition:** Has gender (`Boys`, `Girls`, `Total`), but **no social category breakdown** (only `All Categories`).
   - *Impact on dashboard:* Demographic intersectionality (e.g., SC Girls dropout vs retention) can only be analyzed on the Dropout dataset.

3. **Temporal Inconsistencies in Retention:**
   - Retention files report years 2016-17, 2017-18, and 2018-19, but only as single national aggregate rows (`All India`). Full state-level coverage begins strictly in 2019-20.

4. **Changing State / UT Administrative Counts:**
   - `2019-20`: 38 states/UTs (prior to Jammu & Kashmir reorganization and Dadra & Nagar Haveli / Daman & Diu merger).
   - `2020-21` & `2021-22`: 37 states/UTs.
   - `2022-23` through `2025-26`: 36 states/UTs.
   - *Impact on dashboard:* State-level longitudinal comparisons require normalization to avoid artificial disappearance or shifts in territory counts.

5. **Missing Values (`NaN` in `value`):**
   - 4 rows in `all_school_dropout_clean.csv`
   - 5 rows in `government_dropout_clean.csv`
   - 27 rows in `retention_clean.csv`
   - 9 rows in `transition_clean.csv`
   - These are genuine missing observations and must be handled using explicit indicators rather than silent zero-filling.

6. **Massive Datasets Exceeding 50 MB in `data/big/`:**
   - 6 files total ~20.9 GB (over 36.88 million rows).
   - `rural_urban_clean.csv` (7.44 GB, 13.3M rows)
   - `enrolment_clean.csv` (6.49 GB, 11.7M rows)
   - `government_enrolment_clean.csv` (4.89 GB, 8.8M rows)
   - `infrastructure_clean.csv` (1.04 GB, 1.79M rows)
   - `government_infrastructure_clean.csv` (493 MB, 859K rows)
   - `inherited_phase2/quarantined_records.csv` (537 MB, 449K rows)
   - *Impact on dashboard:* Attempting to load any of these into Streamlit will exhaust available RAM. Any rural/urban or infrastructure figures required by the course must be aggregated offline via batch scripts into lightweight files stored in `data/app/`.
