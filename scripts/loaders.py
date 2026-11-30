"""Data loader and filtering utilities for UDISE+ School Education Dashboard.

All functions use @cache_data for performance and validate column schemas.
Only reads from data/app/ directory.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple, Union

import numpy as np
import pandas as pd
try:
    import streamlit as st
    cache_data = st.cache_data
except ImportError:
    # Graceful fallback when imported outside Streamlit runtime
    def cache_data(*args, **kwargs):
        def decorator(f):
            return f
        if len(args) == 1 and callable(args[0]):
            return args[0]
        return decorator

REPOSITORY_DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
DATA_ROOT = os.path.expanduser(os.environ.get("DEV_AAT_DATA_DIR", REPOSITORY_DATA))
DATA_APP_DIR = os.path.join(DATA_ROOT, "app")
DATA_RAW_DIR = os.path.join(DATA_ROOT, "raw_small")
RUNTIME_INPUTS = (
    ("app", "app_dropout.csv"), ("app", "app_mpi.csv"), ("app", "app_national.csv"),
    ("app", "app_national_rates.csv"), ("app", "app_national_retention.csv"),
    ("app", "app_ptr.csv"), ("app", "app_retention.csv"), ("app", "app_transition.csv"),
    ("app", "heatmap_secondary.csv"), ("app", "state_geo_mapping.csv"),
    ("raw_small", "source_registry.csv"), ("raw_small", "government_dropout_clean.csv"),
    ("raw_small", "government_retention_clean.csv"), ("raw_small", "government_ptr_clean.csv"),
)


def missing_runtime_inputs():
    return [f"{folder}/{name}" for folder, name in RUNTIME_INPUTS
            if not os.path.isfile(os.path.join(DATA_ROOT, folder, name))]

# Expected required columns for validation
REQUIRED_COLUMNS: Dict[str, List[str]] = {
    "app_dropout.csv": [
        "state", "year", "level", "gender", "social_category", "management",
        "value", "unit", "method_series", "break_flag", "level_group", "is_standard_level"
    ],
    "app_retention.csv": [
        "state", "year", "level", "gender", "social_category", "management",
        "value", "unit", "method_series", "break_flag", "is_standard_level"
    ],
    "app_transition.csv": [
        "state", "year", "level", "gender", "social_category", "management",
        "value", "unit", "method_series", "break_flag", "is_standard_level"
    ],
    "app_ptr.csv": [
        "state", "year", "level", "management", "value"
    ],
    "app_national_rates.csv": [
        "state", "year", "level", "gender", "social_category", "management",
        "indicator", "value", "unit", "method_series", "value_type"
    ],
    "app_national.csv": [
        "state", "year", "level", "gender", "social_category", "management",
        "indicator", "value", "unit", "method_series", "value_type"
    ],
    "app_national_retention.csv": [
        "state", "year", "level", "gender", "social_category", "management",
        "value", "unit", "method_series", "is_standard_level"
    ],
    "app_mpi.csv": [
        "state", "survey_round", "reference_period", "indicator", "location", "value", "unit"
    ],
    "heatmap_secondary.csv": [
        "state", "year", "value", "method_series"
    ],
    "state_geo_mapping.csv": [
        "clean_name", "geojson_name", "matched"
    ],
    "app_state_lookup.csv": [
        "raw_name", "clean_name"
    ],
    "app_dropout_district.csv": [
        "state", "district", "year", "level", "gender", "social_category", "management", "value"
    ],
    "app_dropout_kerala.csv": [
        "state", "year", "level", "gender", "social_category", "management", "value"
    ]
}


def _validate_columns(df: pd.DataFrame, filename: str) -> None:
    """Validate that required columns exist in the loaded DataFrame."""
    required = REQUIRED_COLUMNS.get(filename, [])
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(
            f"Schema validation failed for '{filename}': missing expected column(s) {missing}"
        )


def _load_csv(filename: str) -> pd.DataFrame:
    """Internal helper to load and validate a CSV from data/app/."""
    filepath = os.path.join(DATA_APP_DIR, filename)
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"App data file not found at: {filepath}")
    df = pd.read_csv(filepath)
    _validate_columns(df, filename)
    return df


# -----------------------------------------------------------------------------
# Cached Loaders
# -----------------------------------------------------------------------------

@cache_data
def load_dropout() -> pd.DataFrame:
    """Load app_dropout.csv."""
    return _load_csv("app_dropout.csv")


@cache_data
def load_retention() -> pd.DataFrame:
    """Load app_retention.csv."""
    return _load_csv("app_retention.csv")


@cache_data
def load_transition() -> pd.DataFrame:
    """Load app_transition.csv."""
    return _load_csv("app_transition.csv")


@cache_data
def load_ptr() -> pd.DataFrame:
    """Load app_ptr.csv."""
    return _load_csv("app_ptr.csv")


@cache_data
def load_national_rates() -> pd.DataFrame:
    """Load app_national_rates.csv (only rate/percentage/ratio indicators)."""
    return _load_csv("app_national_rates.csv")


@cache_data
def load_national() -> pd.DataFrame:
    """Load app_national.csv (all national indicators including counts)."""
    return _load_csv("app_national.csv")


@cache_data
def load_national_retention() -> pd.DataFrame:
    """Load app_national_retention.csv."""
    return _load_csv("app_national_retention.csv")


@cache_data
def load_mpi() -> pd.DataFrame:
    """Load app_mpi.csv."""
    return _load_csv("app_mpi.csv")


@cache_data
def load_heatmap_secondary() -> pd.DataFrame:
    """Load heatmap_secondary.csv."""
    return _load_csv("heatmap_secondary.csv")


@cache_data
def load_state_geo_mapping() -> pd.DataFrame:
    """Load state_geo_mapping.csv."""
    return _load_csv("state_geo_mapping.csv")


@cache_data
def load_state_lookup() -> pd.DataFrame:
    """Load app_state_lookup.csv."""
    return _load_csv("app_state_lookup.csv")


@cache_data
def load_dropout_district() -> pd.DataFrame:
    """Load app_dropout_district.csv."""
    return _load_csv("app_dropout_district.csv")


@cache_data
def load_dropout_kerala() -> pd.DataFrame:
    """Load app_dropout_kerala.csv."""
    return _load_csv("app_dropout_kerala.csv")


@cache_data
def load_geojson() -> Dict[str, Any]:
    """Load india_states.geojson."""
    geojson_path = os.path.join(REPOSITORY_DATA, "app", "india_states.geojson")
    if not os.path.exists(geojson_path):
        raise FileNotFoundError(f"GeoJSON map file not found at: {geojson_path}")
    with open(geojson_path, "r", encoding="utf-8") as f:
        return json.load(f)


# -----------------------------------------------------------------------------
# Filtering & Query Helpers
# -----------------------------------------------------------------------------

def _to_list(val: Optional[Union[str, int, Sequence[Union[str, int]]]]) -> Optional[List[Any]]:
    """Convert a single value or collection to a list, or return None."""
    if val is None:
        return None
    if isinstance(val, (str, int, float, bool)):
        return [val]
    return list(val)


def filter_data(
    df: pd.DataFrame,
    states: Optional[Union[str, Sequence[str]]] = None,
    years: Optional[Union[str, Sequence[str]]] = None,
    levels: Optional[Union[str, Sequence[str]]] = None,
    level_groups: Optional[Union[str, Sequence[str]]] = None,
    genders: Optional[Union[str, Sequence[str]]] = None,
    social_categories: Optional[Union[str, Sequence[str]]] = None,
    managements: Optional[Union[str, Sequence[str]]] = None,
    is_standard_only: Optional[bool] = None,
    include_pre_merger: bool = False,
) -> pd.DataFrame:
    """Filter DataFrame by common educational dimensions.

    Parameters
    ----------
    df : pd.DataFrame
        Input dataset from data/app/
    states : str or sequence of str, optional
        Target state names.
    years : str or sequence of str, optional
        Academic year strings (e.g. '2020-21').
    levels : str or sequence of str, optional
        Educational stage strings (e.g. 'Secondary').
    level_groups : str or sequence of str, optional
        Level group strings ('Primary', 'Upper Primary', 'Secondary', 'NEP_stage').
    genders : str or sequence of str, optional
        Gender strings ('Total', 'Boys', 'Girls').
    social_categories : str or sequence of str, optional
        Social category strings ('All Categories', 'SC', 'ST').
    managements : str or sequence of str, optional
        School management category ('All Managements', 'Government', 'All').
    is_standard_only : bool, optional
        If True, restricts to standard stages (is_standard_level == True).
    include_pre_merger : bool, default False
        Whether to include historical pre-merger territories
        ('Dadra and Nagar Haveli', 'Daman and Diu'). If False and specific states
        are not explicitly selected, pre_merger rows are excluded to avoid double-counting.

    Returns
    -------
    pd.DataFrame
        Filtered subset.
    """
    filtered = df.copy()

    # Handle pre-merger rule
    state_list = _to_list(states)
    if "pre_merger" in filtered.columns:
        if state_list:
            # If user explicitly requested pre-merger states, keep them
            pre_merger_names = {"Dadra and Nagar Haveli", "Daman and Diu"}
            requested_pre_merger = any(s in pre_merger_names for s in state_list)
            if not requested_pre_merger and not include_pre_merger:
                filtered = filtered[~filtered["pre_merger"]]
        else:
            if not include_pre_merger:
                filtered = filtered[~filtered["pre_merger"]]

    if state_list is not None and "state" in filtered.columns:
        filtered = filtered[filtered["state"].isin(state_list)]

    year_list = _to_list(years)
    if year_list is not None and "year" in filtered.columns:
        filtered = filtered[filtered["year"].isin(year_list)]

    level_list = _to_list(levels)
    if level_list is not None and "level" in filtered.columns:
        filtered = filtered[filtered["level"].isin(level_list)]

    lg_list = _to_list(level_groups)
    if lg_list is not None and "level_group" in filtered.columns:
        filtered = filtered[filtered["level_group"].isin(lg_list)]

    gender_list = _to_list(genders)
    if gender_list is not None and "gender" in filtered.columns:
        filtered = filtered[filtered["gender"].isin(gender_list)]

    sc_list = _to_list(social_categories)
    if sc_list is not None and "social_category" in filtered.columns:
        filtered = filtered[filtered["social_category"].isin(sc_list)]

    mgt_list = _to_list(managements)
    if mgt_list is not None and "management" in filtered.columns:
        filtered = filtered[filtered["management"].isin(mgt_list)]

    if is_standard_only is not None and "is_standard_level" in filtered.columns:
        filtered = filtered[filtered["is_standard_level"] == is_standard_only]

    return filtered


def detect_method_break(years_or_df: Union[Sequence[str], pd.DataFrame]) -> Tuple[bool, str]:
    """Detect whether a collection of years or DataFrame crosses the UDISE+ method break.

    UDISE+ methodology changed between 2021-22 (school-wise aggregate reporting)
    and 2022-23 (student-wise child-tracking reporting).

    Returns
    -------
    (bool, str)
        Tuple of (has_break, message).
    """
    if isinstance(years_or_df, pd.DataFrame):
        if "year" in years_or_df.columns:
            years = set(years_or_df["year"].dropna().unique())
        else:
            return False, ""
    else:
        years = set(years_or_df)

    school_wise_years = {"2018-19", "2019-20", "2020-21", "2021-22"}
    student_wise_years = {"2022-23", "2023-24", "2024-25", "2025-26"}

    has_school_wise = bool(years.intersection(school_wise_years))
    has_student_wise = bool(years.intersection(student_wise_years))

    if has_school_wise and has_student_wise:
        msg = (
            "⚠️ **Methodology Change Warning:** The selected period spans both "
            "**school-wise** reporting (up to 2021-22) and **student-wise** tracking (from 2022-23 onwards). "
            "Rates across the 2021-22 / 2022-23 boundary are not directly comparable due to data collection methodology reforms."
        )
        return True, msg
    elif has_school_wise:
        return False, "ℹ️ Active methodology series: **School-wise** (up to 2021-22)."
    elif has_student_wise:
        return False, "ℹ️ Active methodology series: **Student-wise** (from 2022-23 onwards)."
    return False, ""


def get_available_filter_options(df: pd.DataFrame) -> Dict[str, List[str]]:
    """Return sorted unique options available in DataFrame for UI controls."""
    options: Dict[str, List[str]] = {}
    for col in ["year", "level", "level_group", "gender", "social_category", "management", "state"]:
        if col in df.columns:
            # Exclude pre-merger states from generic state dropdown by default unless explicitly needed
            if col == "state" and "pre_merger" in df.columns:
                vals = df[~df["pre_merger"]]["state"].dropna().unique().tolist()
            else:
                vals = df[col].dropna().unique().tolist()
            options[col] = sorted(vals)
    return options


def get_latest_national_metric(
    national_rates_df: pd.DataFrame,
    indicator: str,
    level: str = "Secondary",
    gender: str = "Total",
    social_category: str = "All Categories",
    management: str = "All Managements",
    target_year: Optional[str] = None,
) -> Dict[str, Any]:
    """Retrieve the latest or target year value, previous value, change, and year for a national metric.

    Parameters
    ----------
    national_rates_df : pd.DataFrame
        Loaded app_national_rates.csv
    indicator : str
        Indicator name (e.g. 'dropout_rate', 'retention_rate')
    level : str
        Level name (e.g. 'Secondary')
    gender : str
        Gender category ('Total', 'Boys', 'Girls')
    social_category : str
        Social group ('All Categories', 'SC', 'ST')
    management : str
        School management ('All Managements')
    target_year : str, optional
        Target academic year. If None, uses the latest available year.

    Returns
    -------
    dict
        Dictionary with keys: 'latest_year', 'latest_value', 'prev_year', 'prev_value',
        'change', 'unit', 'method_series', 'has_break'.
    """
    sub = national_rates_df[
        (national_rates_df["indicator"] == indicator) &
        (national_rates_df["level"] == level)
    ]

    sub = sub[
        sub["gender"].eq(gender) & sub["social_category"].eq(social_category)
        & sub["management"].eq(management)
    ].sort_values("year").reset_index(drop=True)
    if sub["year"].duplicated().any():
        raise ValueError("National indicator has multiple records for the same analytical key.")

    if sub.empty or (target_year is not None and not sub["year"].eq(target_year).any()):
        return {
            "latest_year": None,
            "latest_value": np.nan,
            "prev_year": None,
            "prev_value": np.nan,
            "change": np.nan,
            "unit": "%",
            "method_series": None,
            "has_break": False,
        }

    if target_year is not None and target_year in sub["year"].values:
        target_idx = sub[sub["year"] == target_year].index[-1]
        latest_row = sub.loc[target_idx]
        prev_row = sub.loc[target_idx - 1] if target_idx > 0 else None
    else:
        latest_row = sub.iloc[-1]
        prev_row = sub.iloc[-2] if len(sub) >= 2 else None

    latest_val = latest_row["value"]
    latest_yr = latest_row["year"]
    unit = latest_row.get("unit", "percent")
    method_series = latest_row.get("method_series", "")

    if prev_row is not None:
        prev_val = prev_row["value"]
        prev_yr = prev_row["year"]
        change = latest_val - prev_val if (pd.notna(latest_val) and pd.notna(prev_val)) else np.nan
        has_break = prev_row.get("method_series") != latest_row.get("method_series")
        if has_break or int(latest_yr[:4]) - int(prev_yr[:4]) != 1:
            change = np.nan
    else:
        prev_val = np.nan
        prev_yr = None
        change = np.nan
        has_break = False

    return {
        "latest_year": latest_yr,
        "latest_value": latest_val,
        "prev_year": prev_yr,
        "prev_value": prev_val,
        "change": change,
        "unit": unit,
        "method_series": method_series,
        "has_break": has_break,
    }
