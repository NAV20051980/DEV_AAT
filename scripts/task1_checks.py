#!/usr/bin/env python3
import pandas as pd
import numpy as np

# ─────────────────────────────────────────────────────────────
# Task 1a: Dropout values > 40
# ─────────────────────────────────────────────────────────────
print("=== TASK 1A: DROPOUT VALUES > 40 ===")
app_drop = pd.read_csv('data/app/app_dropout.csv')
raw_drop = pd.read_csv('data/raw_small/dropout_clean.csv')

high_drop = app_drop[app_drop['value'] > 40].copy()
print(f"Total rows with value > 40: {len(high_drop)}")
print(high_drop[['state', 'year', 'level', 'gender', 'social_category', 'management', 'value', 'source_id']].to_string())

print("\n--- Detailed Raw Attributes ---")
for idx, r in high_drop.iterrows():
    # Find matching row in raw_drop
    match = raw_drop[
        (raw_drop['state_ut'] == r['state']) &
        (raw_drop['academic_year'] == r['year']) &
        (raw_drop['gender'] == r['gender']) &
        (raw_drop['social_category'] == r['social_category']) &
        (raw_drop['management_category'] == r['management']) &
        (raw_drop['source_id'] == r['source_id']) &
        (raw_drop['indicator'] == 'dropout_rate')
    ]
    # If level is matched
    if len(match) > 1:
        match = match[
            (match['education_level'] == r['level']) |
            (match['original_education_level'] == r['level'])
        ]
    for _, m in match.iterrows():
        print(f"Index: {idx}")
        print(f"  State: {m['state_ut']}, Year: {m['academic_year']}, Level: {m['education_level']}, OrigLevel: {m['original_education_level']}")
        print(f"  Gender: {m['gender']}, Cat: {m['social_category']}, Mgmt: {m['management_category']}")
        print(f"  Value: {m['value']}, Raw Value: {m['raw_value']}, Unit: {m['unit']}")
        print(f"  Original Column Header: {m['original_column_header']}")
        print(f"  Source ID: {m['source_id']}, Source Row: {m['source_row']}, Source Col: {m['source_column']}")
        print(f"  Footnote: {m['footnote_marker']}, Missing Reason: {m['missing_reason']}")
        print(f"  Raw Record Context / Title / Notes: {m['comparability_note']}")
        print()

# ─────────────────────────────────────────────────────────────
# Task 1b: PTR Zeros
# ─────────────────────────────────────────────────────────────
print("\n=== TASK 1B: PTR ZERO VALUES ===")
app_ptr = pd.read_csv('data/app/app_ptr.csv')
raw_ptr = pd.read_csv('data/raw_small/ptr_clean.csv')
raw_gptr = pd.read_csv('data/raw_small/government_ptr_clean.csv')

zeros = app_ptr[app_ptr['value'] == 0]
print(f"Total zero PTR rows in app_ptr: {len(zeros)} out of {len(app_ptr)}")
print("\nCount by Management:")
print(zeros['management'].value_counts())

print("\nCount by Year and Level:")
print(pd.crosstab(zeros['level'], zeros['year'], margins=True))

print("\n--- Inspecting Raw Records for PTR Zeros ---")
# Check how many zeros in raw_ptr vs raw_gptr
print(f"Zeros in raw_ptr (All Managements, pupil_teacher_ratio): {(raw_ptr[raw_ptr['indicator']=='pupil_teacher_ratio']['value']==0).sum()}")
gptr_zeros = raw_gptr[raw_gptr['value'] == 0]
print(f"Zeros in raw_gptr: {len(gptr_zeros)} out of {len(raw_gptr)}")
print("raw_gptr zeros by raw_value:")
print(gptr_zeros['raw_value'].value_counts(dropna=False).head(10))
print("raw_gptr zeros by missing_reason:")
print(gptr_zeros['missing_reason'].value_counts(dropna=False))
print("raw_gptr zeros sample:")
print(gptr_zeros[['state_ut', 'academic_year', 'indicator', 'value', 'raw_value', 'missing_reason', 'footnote_marker', 'original_column_header', 'source_row']].head(15).to_string())

# Non-zeros in raw_gptr
print("\nraw_gptr non-zero value stats:")
gptr_nonzero = raw_gptr[raw_gptr['value'] > 0]
print(f"Non-zero count in raw_gptr: {len(gptr_nonzero)}")
print(gptr_nonzero['value'].describe())

# ─────────────────────────────────────────────────────────────
# Task 1c: National indicators and units
# ─────────────────────────────────────────────────────────────
print("\n=== TASK 1C: NATIONAL INDICATORS AND VALUE RANGES ===")
app_nat = pd.read_csv('data/app/app_national.csv')
ind_unit = app_nat.groupby(['indicator', 'unit']).agg(
    count=('value', 'count'),
    min_val=('value', 'min'),
    max_val=('value', 'max'),
    median_val=('value', 'median'),
    blanks=('value', lambda x: x.isna().sum())
).reset_index()

pd.set_option('display.max_rows', 100)
pd.set_option('display.max_columns', 10)
pd.set_option('display.width', 1000)
print(ind_unit.to_string(index=False))
