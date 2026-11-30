"""Validation helpers for jurisdiction-level research tables."""

import pandas as pd


def mpi_headcounts(frame: pd.DataFrame) -> pd.DataFrame:
    """Keep one NFHS-5 headcount per jurisdiction, retaining source provenance."""
    selected = frame.loc[
        frame["indicator"].eq("headcount_ratio")
        & frame["survey_round"].eq("NFHS-5")
        & frame["location"].eq("Not specified")
    ].dropna(subset=["value"])
    if selected.groupby("state")["value"].nunique().gt(1).any():
        raise ValueError("Conflicting NFHS-5 MPI observations require source review.")
    fields = {"mpi_headcount_ratio": ("value", "first")}
    if "source_id" in selected:
        fields["mpi_source_ids"] = ("source_id", lambda values: " | ".join(sorted(set(values.dropna()))))
    return selected.groupby("state", as_index=False).agg(**fields)
