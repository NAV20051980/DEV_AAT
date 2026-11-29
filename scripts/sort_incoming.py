#!/usr/bin/env python3
"""
sort_incoming.py
Sorts files dropped into data/incoming/ according to project rules:
1. Files >= 50 MB -> data/big/ (preserving relative subfolder)
2. .csv files < 50 MB -> data/raw_small/
3. Documentation and code (.md, .py, .json, .txt) -> docs/ (preserving inherited_phase2/ hierarchy)

Uses standard library only and never opens or reads file contents (uses os.stat only).
Supports --dry-run to inspect the plan before moving files.
"""

import os
import sys
import shutil
import argparse
import csv
from collections import Counter


def get_inventory(incoming_dir):
    """Walk incoming_dir recursively and record metadata via os.stat only."""
    records = []
    if not os.path.exists(incoming_dir):
        return records

    for root, dirs, files in os.walk(incoming_dir):
        for f in files:
            full_path = os.path.join(root, f)
            rel_path = os.path.relpath(full_path, incoming_dir)
            st = os.stat(full_path)
            size_bytes = st.st_size
            size_mb = size_bytes / (1024 * 1024)
            _, ext = os.path.splitext(f)
            records.append({
                "full_path": full_path,
                "rel_path": rel_path,
                "filename": f,
                "extension": ext.lower(),
                "size_bytes": size_bytes,
                "size_mb": size_mb,
            })
    return records


def plan_destination(record):
    """Determine destination and rule applied for a given record."""
    size_mb = record["size_mb"]
    ext = record["extension"]
    rel_path = record["rel_path"]

    # Rule 1: Files >= 50 MB keep relative subfolder under data/big/
    if size_mb >= 50.0:
        rule = ">= 50 MB -> data/big/ (keep relative subfolder)"
        dest = os.path.join("data", "big", rel_path)
    # Rule 2: CSV files < 50 MB go to data/raw_small/
    elif ext == ".csv":
        rule = "< 50 MB .csv -> data/raw_small/"
        dest = os.path.join("data", "raw_small", record["filename"])
    # Rule 3: Docs and code (.md, .py, .json, .txt) go to docs/ keeping structure
    elif ext in [".md", ".py", ".json", ".txt"]:
        rule = f"{ext} doc/code -> docs/ (keep inherited_phase2 structure)"
        dest = os.path.join("docs", rel_path)
    else:
        rule = f"UNKNOWN ({ext}) -> ask user"
        dest = os.path.join("unknown", rel_path)

    return dest, rule


def print_inventory_table(records):
    """Print inventory table sorted by size, largest first."""
    sorted_records = sorted(records, key=lambda x: x["size_bytes"], reverse=True)
    print("\n" + "=" * 90)
    print("INVENTORY OF data/incoming/ (Sorted by size, largest first)")
    print("=" * 90)
    print(f"{'Path':<62} | {'Ext':<6} | {'Size (MB)':>12}")
    print("-" * 90)
    for r in sorted_records:
        rel_disp = r["rel_path"].replace("\\", "/")
        print(f"{rel_disp:<62} | {r['extension']:<6} | {r['size_mb']:>12.3f}")
    print("-" * 90)
    total_mb = sum(r["size_mb"] for r in records)
    print(f"Total files: {len(records)} | Total size: {total_mb:,.3f} MB ({total_mb / 1024:,.3f} GB)")
    print("=" * 90 + "\n")


def clean_empty_subdirs(directory):
    """Remove empty subdirectories inside directory, leaving directory itself."""
    for root, dirs, files in os.walk(directory, topdown=False):
        if root != directory:
            try:
                os.rmdir(root)
            except OSError:
                pass


def main():
    parser = argparse.ArgumentParser(description="Sort files in data/incoming/")
    parser.add_argument("--dry-run", action="store_true", help="Print the sorting plan without moving files")
    parser.add_argument("--incoming", default=os.path.join("data", "incoming"), help="Incoming directory")
    args = parser.parse_args()

    incoming_dir = os.path.abspath(args.incoming)
    if not os.path.exists(incoming_dir):
        print(f"Error: incoming directory '{incoming_dir}' does not exist.")
        sys.exit(1)

    records = get_inventory(incoming_dir)
    if not records:
        print("data/incoming/ is empty. Nothing to sort.")
        return

    # Print inventory table (Task 1)
    print_inventory_table(records)

    # Build plan
    plan = []
    dest_counts = Counter()
    collisions = []

    for r in records:
        dest, rule = plan_destination(r)
        dest_norm = os.path.normpath(dest)
        plan.append({
            "record": r,
            "dest": dest_norm,
            "rule": rule
        })
        dest_counts[dest_norm] += 1
        if os.path.exists(dest_norm) and not os.path.samefile(r["full_path"], dest_norm):
            collisions.append((r["rel_path"], dest_norm, "Destination already exists on disk"))

    for dest, count in dest_counts.items():
        if count > 1:
            sources = [p["record"]["rel_path"] for p in plan if p["dest"] == dest]
            collisions.append((sources, dest, "Multiple files map to the same destination"))

    # Print plan (Task 2)
    print("=" * 110)
    print(f"SORTING PLAN ({'[DRY RUN]' if args.dry_run else '[EXECUTION]'})")
    print("=" * 110)
    print(f"{'Source Path':<50} -> {'Destination Path':<42} | {'MB':>8} | Rule")
    print("-" * 110)
    for p in plan:
        src_disp = p["record"]["rel_path"].replace("\\", "/")
        dest_disp = p["dest"].replace("\\", "/")
        print(f"{src_disp:<50} -> {dest_disp:<42} | {p['record']['size_mb']:>8.2f} | {p['rule']}")
    print("-" * 110)

    if collisions:
        print("\n[ERROR] COLLISION DETECTED! Aborting to prevent file overwrite.")
        for col in collisions:
            print(f"  Conflict: {col}")
        sys.exit(2)

    if args.dry_run:
        print("\n[DRY RUN COMPLETE] No files were moved. Plan verified with zero collisions.\n")
        return

    # Actual Move
    print("\nExecuting moves (shutil.move)...")
    log_rows = []
    for p in plan:
        src = p["record"]["full_path"]
        dest = p["dest"]
        dest_dir = os.path.dirname(dest)
        if dest_dir:
            os.makedirs(dest_dir, exist_ok=True)
        shutil.move(src, dest)
        log_rows.append({
            "original_path": p["record"]["rel_path"].replace("\\", "/"),
            "new_path": dest.replace("\\", "/"),
            "size_mb": f"{p['record']['size_mb']:.3f}",
            "rule_applied": p["rule"]
        })

    # Clean empty subfolders inside incoming
    clean_empty_subdirs(incoming_dir)

    # Write docs/sort_log.csv
    log_dir = "docs"
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "sort_log.csv")
    with open(log_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["original_path", "new_path", "size_mb", "rule_applied"])
        writer.writeheader()
        writer.writerows(log_rows)

    print(f"\nSuccessfully moved {len(plan)} files.")
    print(f"Sort log written to {log_file}.")
    remaining = [f for _, _, files in os.walk(incoming_dir) for f in files]
    if remaining:
        print(f"Warning: {len(remaining)} files still remain in {incoming_dir}: {remaining}")
    else:
        print(f"Verified: {incoming_dir} is now empty.")


if __name__ == "__main__":
    main()
