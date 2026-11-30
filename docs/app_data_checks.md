# App Data Validation Report

**Total files in `data/app/`:** 14

**Total size of `data/app/`:** 7.11 MB
✅ **Validation Pass:** Total size is well under 50 MB limit.

## 1. Output Files Summary

| Output File | Rows / Features | Columns | Size (KB) |
| :--- | ---: | ---: | ---: |
| `app_dropout.csv` | 3,734 rows | 15 | 515.4 |
| `app_dropout_district.csv` | 590 rows | 14 | 66.0 |
| `app_dropout_kerala.csv` | 47 rows | 13 | 4.9 |
| `app_mpi.csv` | 864 rows | 9 | 66.3 |
| `app_national.csv` | 4,316 rows | 15 | 854.6 |
| `app_national_rates.csv` | 1,380 rows | 15 | 245.8 |
| `app_national_retention.csv` | 75 rows | 14 | 9.2 |
| `app_ptr.csv` | 10,546 rows | 5 | 462.7 |
| `app_retention.csv` | 2,712 rows | 14 | 341.9 |
| `app_state_lookup.csv` | 110 rows | 2 | 3.4 |
| `app_transition.csv` | 2,277 rows | 14 | 323.1 |
| `heatmap_secondary.csv` | 253 rows | 4 | 9.1 |
| `india_states.geojson` | 36 features | N/A | 4,377.0 |
| `state_geo_mapping.csv` | 39 rows | 3 | 1.1 |

## 2. Duplicate Rows Validation

Checking uniqueness on primary key `(state, year, level, gender, social_category, management)`:

- `app_dropout.csv`: **0 duplicates** on key `(state, year, level, gender, social_category, management)` ✅
- `app_retention.csv`: **0 duplicates** on key `(state, year, level, gender, social_category, management)` ✅
- `app_transition.csv`: **0 duplicates** on key `(state, year, level, gender, social_category, management)` ✅
- `app_national_retention.csv`: **0 duplicates** on key `(state, year, level, gender, social_category, management)` ✅

## 3. Value Metrics & Quality Checks

| File | Value Min | Value Max | Blanks (NaN) | Exact Zeros | Values > 100 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `app_dropout.csv` | 0.00 | 96.00 | 9 | 666 | 0 |
| `app_dropout_district.csv` | 0.00 | 14.00 | 0 | 175 | 0 |
| `app_dropout_kerala.csv` | 0.00 | 1.35 | 0 | 3 | 0 |
| `app_mpi.csv` | 0.00 | 56.00 | 0 | 6 | 0 |
| `app_national.csv` | 0.00 | 1277899944.00 | 0 | 1 | 2,929 |
| `app_national_rates.csv` | 0.00 | 871.00 | 0 | 1 | 5 |
| `app_national_retention.csv` | 40.00 | 98.40 | 0 | 0 | 0 |
| `app_ptr.csv` | 1.00 | 239.00 | 3,234 | 0 | 3 |
| `app_retention.csv` | 10.60 | 100.00 | 27 | 0 | 0 |
| `app_transition.csv` | 31.30 | 119.61 | 9 | 0 | 96 |
| `heatmap_secondary.csv` | 0.00 | 34.30 | 0 | 4 | 0 |

## 4. Exact Zeros by Educational Level × Academic Year

### `app_dropout.csv` (Total Zeros: 666)

| Level | 2018-19 | 2019-20 | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | 2025-26 | Total |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Middle (Class VI to Class VIII) | 0 | 0 | 0 | 0 | 0 | 14 | 0 | 0 | 14 |
| Preparatory (Class III to Class V) | 0 | 0 | 0 | 0 | 0 | 23 | 0 | 0 | 23 |
| Primary | 14 | 60 | 69 | 60 | 31 | 9 | 66 | 44 | 353 |
| Secondary | 0 | 11 | 19 | 18 | 0 | 0 | 2 | 1 | 51 |
| Upper Primary | 0 | 49 | 69 | 57 | 11 | 4 | 19 | 16 | 225 |

### `app_retention.csv` (Total Zeros: 0)

No exact zeros present (or all placeholder zeros converted to NaN) ✅

### `app_transition.csv` (Total Zeros: 0)

No exact zeros present (or all placeholder zeros converted to NaN) ✅

### `app_ptr.csv` (Total Zeros: 0)

No exact zeros present (or all placeholder zeros converted to NaN) ✅

## 5. Number of States/UTs Covered per Year

| Output File | 2018-19 | 2019-20 | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | 2025-26 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `app_dropout.csv` | 37 | 38 | 38 | 37 | 36 | 36 | 36 | 36 |
| `app_retention.csv` | 0 | 37 | 36 | 36 | 36 | 36 | 36 | 36 |
| `app_transition.csv` | 0 | 37 | 36 | 36 | 36 | 36 | 36 | 36 |
| `app_ptr.csv` | 0 | 37 | 36 | 36 | 36 | 36 | 36 | 36 |
| `heatmap_secondary.csv` | 0 | 37 | 36 | 36 | 36 | 36 | 36 | 36 |

