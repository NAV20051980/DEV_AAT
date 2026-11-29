#!/usr/bin/env python3
"""Step A: Inspect dropout data and produce docs/dropout_inspection.md"""
import pandas as pd
import numpy as np
import os, io

out = io.StringIO()

def w(s=""):
    print(s)
    out.write(s + "\n")

# ── Load files ──
df = pd.read_csv("data/raw_small/dropout_clean.csv")
adf = pd.read_csv("data/raw_small/all_school_dropout_clean.csv")

w("# Dropout Data Inspection Report\n")

# ── 1. Row counts: management_category x academic_year ──
w("## 1. Row Counts by management_category × academic_year\n")
ct = pd.crosstab(df["management_category"], df["academic_year"])
w("| Management | " + " | ".join(ct.columns) + " | Total |")
w("| :--- | " + " | ".join(["---:"] * len(ct.columns)) + " | ---: |")
for mgmt in ct.index:
    vals = " | ".join(str(ct.loc[mgmt, c]) for c in ct.columns)
    total = ct.loc[mgmt].sum()
    w(f"| {mgmt} | {vals} | {total} |")
grand = ct.sum()
vals = " | ".join(str(grand[c]) for c in ct.columns)
w(f"| **Total** | {vals} | {grand.sum()} |")

# ── 2. Per management: states per year, levels, genders, social cats ──
w("\n## 2. Per Management Category Detail\n")
for mgmt in sorted(df["management_category"].unique()):
    sub = df[df["management_category"] == mgmt]
    spy = sub.groupby("academic_year")["state_ut"].nunique().to_dict()
    levels = sorted(sub["education_level"].dropna().unique())
    genders = sorted(sub["gender"].dropna().unique())
    socials = sorted(sub["social_category"].dropna().unique())
    w(f"### {mgmt}\n")
    w(f"- **States per year:** {spy}")
    w(f"- **Education levels:** {levels}")
    w(f"- **Genders:** {genders}")
    w(f"- **Social categories:** {socials}")
    w("")

# ── 3. Verify all_school keys exist in dropout_clean 'All Managements' ──
w("## 3. Key Verification: all_school_dropout vs dropout_clean (All Managements)\n")
key_cols = ["state_ut", "academic_year", "education_level", "gender", "social_category", "indicator"]
adf_keys = adf[key_cols + ["value"]].copy()
df_am = df[df["management_category"] == "All Managements"][key_cols + ["value"]].copy()

merged = adf_keys.merge(df_am, on=key_cols, how="outer", suffixes=("_all_school", "_dropout"), indicator=True)
left_only = merged[merged["_merge"] == "left_only"]
right_only = merged[merged["_merge"] == "right_only"]
both = merged[merged["_merge"] == "both"]

w(f"- Keys in all_school only (not in dropout All Managements): **{len(left_only)}**")
w(f"- Keys in dropout All Managements only (not in all_school): **{len(right_only)}**")
w(f"- Keys in both: **{len(both)}**")

# Value mismatches where both exist
if len(both) > 0:
    val_mismatch = both[
        (both["value_all_school"].notna() & both["value_dropout"].notna()) &
        (both["value_all_school"] != both["value_dropout"])
    ]
    both_nan_mismatch = both[
        both["value_all_school"].isna() != both["value_dropout"].isna()
    ]
    w(f"- Value mismatches (both non-null, different): **{len(val_mismatch)}**")
    w(f"- NaN asymmetry (one null, other not): **{len(both_nan_mismatch)}**")
    if len(val_mismatch) > 0:
        w("\n**Sample mismatches:**\n")
        w(val_mismatch.head(10).to_markdown(index=False))

if len(right_only) > 0:
    w("\n**Keys only in dropout_clean (extra rows):**\n")
    sample = right_only.head(10)
    w(sample[key_cols].to_markdown(index=False))

w("")

# ── 4. District rows, blank education_level, Kerala source ──
w("## 4. Special Row Counts\n")

# District rows (not blank)
district_rows = df[df["district"].notna() & (df["district"].str.strip() != "")]
w(f"### Rows where district is not blank: **{len(district_rows)}**\n")
if len(district_rows) > 0:
    w("By year:")
    dpy = district_rows.groupby("academic_year").size()
    for yr, cnt in dpy.items():
        w(f"- {yr}: {cnt}")
    w(f"\nSample districts: {sorted(district_rows['district'].unique()[:10])}")
    w("")

# Blank education_level
blank_level = df[df["education_level"].isna() | (df["education_level"].str.strip() == "")]
w(f"### Rows where education_level is blank: **{len(blank_level)}**\n")

# Kerala Economic Review (methodology starts with 'Kerala')
kerala = df[df["methodology"].fillna("").str.startswith("Kerala")]
w(f"### Kerala Economic Review rows (methodology starts with 'Kerala'): **{len(kerala)}**\n")
if len(kerala) > 0:
    w("By year:")
    kpy = kerala.groupby("academic_year").size()
    for yr, cnt in kpy.items():
        w(f"- {yr}: {cnt}")
    w(f"\nMethodology values: {sorted(kerala['methodology'].unique())}")
    w(f"States: {sorted(kerala['state_ut'].unique())}")
else:
    # Try broader search
    meth_vals = df["methodology"].dropna().unique()
    kerala_like = [m for m in meth_vals if "kerala" in m.lower() or "economic review" in m.lower()]
    w(f"No exact match. Methodology values containing 'kerala' or 'economic review': {kerala_like}")
    if kerala_like:
        kerala2 = df[df["methodology"].isin(kerala_like)]
        w(f"Rows matching: {len(kerala2)}")
        w("By year:")
        for yr, cnt in kerala2.groupby("academic_year").size().items():
            w(f"- {yr}: {cnt}")

w("\n### Additional: Unique methodology values\n")
for m in sorted(df["methodology"].dropna().unique()):
    cnt = len(df[df["methodology"] == m])
    w(f"- `{m}`: {cnt} rows")

# ── Save ──
os.makedirs("docs", exist_ok=True)
with open("docs/dropout_inspection.md", "w", encoding="utf-8") as f:
    f.write(out.getvalue())

print("\n\nSaved to docs/dropout_inspection.md")
