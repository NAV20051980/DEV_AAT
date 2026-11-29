# Data Fixes and Transformation Log

This log records all schema enhancements, classifications, and data adjustments applied in Step 5.

## 1. `app_dropout.csv` Enhancements
- **Added `level_group` column**: Classified into `'Primary'`, `'Upper Primary'`, `'Secondary'` for standard stages, and `'NEP_stage'` for `'Preparatory (Class III to Class V)'` and `'Middle (Class VI to Class VIII)'`.
- **Added `is_standard_level` boolean column**: `True` for standard stages (3,483 rows), `False` for NEP and non-standard stages (251 rows).
- **High value audit (Task 2b)**: All 9 rows with values > 40% were confirmed as authentic government-published percentage dropout rates (reflecting tiny minority denominators or documented local tribal dropout). **0 rows set to NaN**.

## 2. `app_ptr.csv` Missing Data Correction
- **Zeros converted to NaN**: Exactly **3,234 rows** with `value == 0.0` were converted to `NaN`.
- **Rationale**: In educational statistics, a Pupil-Teacher Ratio of 0.0 is an artifact of UDISE+ API reporting for non-existent stages (e.g. Higher Secondary in primary local body schools) or uncalculated aggregates. Treating them as zeros artificially depressed state PTR averages.

## 3. `app_national.csv` Segmentation
- **Added `value_type` column**: Classified into `'rate'` (units `percent`, `ratio`, `per school ratio`, `index`; 1,380 rows) and `'count'` (units `students`, `schools`, `books`; 2,936 rows).
- **Created `app_national_rates.csv`**: Contains exclusively the **1,380 rate observations**, ensuring that national benchmark curves and cards never accidentally mix raw school/student counts with percentage rates.

## 4. `is_standard_level` Flag across Retention & Transition
- **`app_retention.csv`**: Added `is_standard_level` (`True` for Primary, Elementary, Secondary, Higher Secondary: 2388 rows; `False` for NEP Foundational, Preparatory, Middle: 324 rows).
- **`app_transition.csv`**: Added `is_standard_level` (`True` for standard 3 transition stages: 1953 rows; `False` for NEP 3 stages: 324 rows).

