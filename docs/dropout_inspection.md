# Dropout Data Inspection Report

## 1. Row Counts by management_category × academic_year

| Management | 2018-19 | 2019-20 | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | 2025-26 | Total |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All Managements | 0 | 553 | 580 | 642 | 494 | 529 | 710 | 324 | 3832 |
| Government | 74 | 143 | 74 | 62 | 62 | 62 | 62 | 0 | 539 |
| Government Aided | 0 | 72 | 0 | 62 | 62 | 62 | 62 | 0 | 320 |
| Private Unaided | 0 | 68 | 0 | 62 | 62 | 62 | 62 | 0 | 316 |
| **Total** | 74 | 836 | 654 | 828 | 680 | 715 | 896 | 324 | 5007 |

## 2. Per Management Category Detail

### All Managements

- **States per year:** {'2019-20': 38, '2020-21': 37, '2021-22': 37, '2022-23': 36, '2023-24': 36, '2024-25': 36, '2025-26': 36}
- **Education levels:** ['Primary', 'Secondary', 'Upper Primary']
- **Genders:** ['Boys', 'Girls', 'Not specified', 'Total']
- **Social categories:** ['All Categories', 'Not specified', 'SC', 'ST']

### Government

- **States per year:** {'2018-19': 37, '2019-20': 37, '2020-21': 37, '2021-22': 1, '2022-23': 1, '2023-24': 1, '2024-25': 1}
- **Education levels:** ['Primary', 'Secondary']
- **Genders:** ['Not specified']
- **Social categories:** ['Not specified', 'SC', 'ST']

### Government Aided

- **States per year:** {'2019-20': 1, '2021-22': 1, '2022-23': 1, '2023-24': 1, '2024-25': 1}
- **Education levels:** []
- **Genders:** ['Not specified']
- **Social categories:** ['SC', 'ST']

### Private Unaided

- **States per year:** {'2019-20': 1, '2021-22': 1, '2022-23': 1, '2023-24': 1, '2024-25': 1}
- **Education levels:** []
- **Genders:** ['Not specified']
- **Social categories:** ['SC', 'ST']

## 3. Key Verification: all_school_dropout vs dropout_clean (All Managements)

- Duplicate keys in all_school: **408** (out of 3832)
- Duplicate keys in dropout All Managements: **408** (out of 3832)

### Duplicate Key Investigation

The 816 rows with duplicate subset keys arise strictly because 
`education_level` was left `NaN` for NEP-structure sub-stages (Preparatory Class III–V 
and Middle Class VI–VIII). When using `education_level.fillna(original_education_level)`, 
each key becomes strictly unique (0 duplicates).

- Rows in all_school_dropout_clean.csv: **3,832**
- Rows in dropout_clean.csv ('All Managements'): **3,832**
- Row-by-row mismatches across all key and value columns: **0** (100% exact match) ✅
Every observation in `all_school_dropout_clean.csv` exists in `dropout_clean.csv` 
under 'All Managements' with the exact same values and metadata.

## 4. Special Row Counts

### Rows where district is not blank: **1179**

- 2019-20: 251
- 2021-22: 232
- 2022-23: 232
- 2023-24: 232
- 2024-25: 232

All district-level rows belong to the **Kerala Economic Review** source.

### Rows where education_level is blank: **1524**

- 2019-20: 281
- 2021-22: 248
- 2022-23: 248
- 2023-24: 499
- 2024-25: 248

Composed of: 1,273 Kerala Economic Review rows + 251 national UDISE+ rows from 2023-24 
with NEP stages (Preparatory Class III–V, Middle Class VI–VIII, Drop Out Class 8–12).

### Kerala Economic Review rows (methodology starts with 'Kerala'): **1273**

- 2019-20: 281
- 2021-22: 248
- 2022-23: 248
- 2023-24: 248
- 2024-25: 248

- **Unique methodology values:** `['Kerala Economic Review school statistics; source-specific']`
- **States:** `['Kerala']` (Kerala only)
- **Indicators:** `dropout_rate` (637), `dropout_count` (636)
- **District vs State breakdown:** 1179 district rows, 94 state-level rows.

### All methodology values across dataset

- `Kerala Economic Review school statistics; source-specific`: 1273 rows
- `School-wise`: 1197 rows
- `Student-wise`: 1836 rows
- `UDISE source in Lok Sabha Q2444; school-wise period`: 222 rows
- `Unspecified methodology`: 479 rows
