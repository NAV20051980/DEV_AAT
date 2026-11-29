#!/usr/bin/env python3
"""
scripts/audit_files.py
Performs a read-only audit of all CSV files in data/raw_small/ and data/big/.
Adheres strictly to the project rules:
- Uses pandas and numpy only (standard library allowed for OS and file stats).
- Never loads a file of 50 MB or more whole.
- For files in data/big/, reads header and first 5 rows with nrows=5.
- Uses chunked counting for big file row counts.
- Outputs and saves docs/audit_files.csv.
"""

import os
import csv
import pandas as pd
import numpy as np

TARGET_COLS = [
    "academic_year",
    "education_level",
    "gender",
    "social_category",
    "management_category",
    "location_category",
    "indicator",
    "unit",
    "methodology",
    "scope_group"
]


def audit_file(file_path):
    file_name = os.path.basename(file_path)
    rel_path = os.path.normpath(file_path).replace("\\", "/")
    size_bytes = os.stat(file_path).st_size
    size_mb = size_bytes / (1024 * 1024)

    is_big = size_mb >= 50.0

    if is_big:
        # Read only header and first 5 rows
        df5 = pd.read_csv(file_path, nrows=5)
        columns = list(df5.columns)

        # Chunked counting of rows using usecols after knowing columns
        first_col = columns[0]
        row_count = 0
        for chunk in pd.read_csv(file_path, usecols=[first_col], chunksize=1000000):
            row_count += len(chunk)

        unique_vals = {}
        for col in TARGET_COLS:
            if col in columns:
                vals = df5[col].dropna().unique().tolist()
                unique_vals[col] = "; ".join(str(v) for v in vals) + " (first 5 rows sample)"
            else:
                unique_vals[col] = "N/A (column absent)"
    else:
        # File under 50 MB: safe to read
        # First check if empty
        try:
            df = pd.read_csv(file_path)
            columns = list(df.columns)
            row_count = len(df)
            unique_vals = {}
            for col in TARGET_COLS:
                if col in columns:
                    if row_count == 0:
                        unique_vals[col] = "EMPTY (0 rows)"
                    else:
                        vals = df[col].dropna().unique().tolist()
                        unique_vals[col] = "; ".join(str(v) for v in vals) if vals else "BLANK/EMPTY"
                else:
                    unique_vals[col] = "N/A (column absent)"
        except pd.errors.EmptyDataError:
            columns = []
            row_count = 0
            unique_vals = {col: "EMPTY FILE" for col in TARGET_COLS}

    record = {
        "file_name": file_name,
        "file_path": rel_path,
        "size_mb": round(size_mb, 3),
        "row_count": row_count,
        "columns": "; ".join(columns),
    }
    for col in TARGET_COLS:
        record[col] = unique_vals.get(col, "")

    return record


def main():
    dirs_to_scan = [os.path.join("data", "raw_small"), os.path.join("data", "big")]
    all_files = []
    for d in dirs_to_scan:
        if os.path.exists(d):
            for root, _, files in os.walk(d):
                for f in sorted(files):
                    if f.endswith(".csv"):
                        all_files.append(os.path.join(root, f))

    all_files.sort(key=lambda p: os.path.normpath(p).replace("\\", "/"))
    print(f"Auditing {len(all_files)} CSV files...")

    records = []
    print("\n" + "=" * 120)
    print(f"{'File Name':<38} | {'Size MB':>10} | {'Rows':>10} | {'Cols':>4}")
    print("=" * 120)
    for p in all_files:
        rec = audit_file(p)
        records.append(rec)
        num_cols = len(rec["columns"].split("; ")) if rec["columns"] else 0
        print(f"{rec['file_name']:<38} | {rec['size_mb']:>10.3f} | {rec['row_count']:>10} | {num_cols:>4}")
    print("=" * 120)

    # Save to docs/audit_files.csv
    os.makedirs("docs", exist_ok=True)
    out_csv = os.path.join("docs", "audit_files.csv")
    fieldnames = ["file_name", "file_path", "size_mb", "row_count", "columns"] + TARGET_COLS
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print(f"\nAudit complete. Successfully written {len(records)} records to {out_csv}.")


if __name__ == "__main__":
    main()
