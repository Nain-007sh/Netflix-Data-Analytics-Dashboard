"""
loader.py
Handles data loading, cleaning helpers, caching, and centralized filtering
for the Netflix Analytics Dashboard.
"""

import ast
import os
import pandas as pd
import streamlit as st

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "netflix_cleaned.csv")


@st.cache_data(show_spinner="Loading Netflix data...")
def load_data(path: str = DATA_PATH) -> pd.DataFrame:
    """Load the cleaned Netflix dataset and perform light, safe enrichment.

    We do NOT invent columns that don't exist in the source file — we only
    parse existing stringified-list columns into real Python lists so they
    can be exploded for genre / country level analysis.
    """
    df = pd.read_csv(path)

    # Parse stringified list columns into real lists (safe fallback to [])
    for col in ["country_list", "genres_list"]:
        if col in df.columns:
            df[col] = df[col].apply(_safe_literal_eval)

    # Normalize types
    if "release_year" in df.columns:
        df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce")
    if "date_added_year" in df.columns:
        df["date_added_year"] = pd.to_numeric(df["date_added_year"], errors="coerce")
    if "date_added" in df.columns:
        df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")

    return df


def _safe_literal_eval(val):
    """Parse a stringified list into a tuple. Tuples (unlike lists) are
    hashable, which keeps Streamlit's cache hasher happy and avoids the
    'unhashable type: list' fallback warning for cached functions that
    take this dataframe as an argument."""
    if isinstance(val, tuple):
        return val
    if isinstance(val, list):
        return tuple(val)
    try:
        parsed = ast.literal_eval(val)
        if isinstance(parsed, (list, tuple)):
            return tuple(str(x).strip() for x in parsed if str(x).strip().lower() != "not specified")
        return ()
    except (ValueError, SyntaxError, TypeError):
        return ()


@st.cache_data(show_spinner=False)
def get_filter_options(df: pd.DataFrame) -> dict:
    """Pre-compute the option lists used to populate sidebar filters."""
    countries = sorted({c for lst in df["country_list"] for c in lst}) if "country_list" in df else []
    genres = sorted({g for lst in df["genres_list"] for g in lst}) if "genres_list" in df else []

    directors = sorted(
        d for d in df["director"].dropna().unique()
        if d and str(d).strip().lower() != "not specified"
    ) if "director" in df else []

    return {
        "type": sorted(df["type"].dropna().unique()) if "type" in df else [],
        "country": countries,
        "genre": genres,
        "rating": sorted(df["rating"].dropna().unique()) if "rating" in df else [],
        "release_year": (
            int(df["release_year"].min()), int(df["release_year"].max())
        ) if "release_year" in df else (0, 0),
        "director": directors,
    }


def apply_filters(df: pd.DataFrame, filters: dict) -> pd.DataFrame:
    """Apply the sidebar filter selections to the dataframe."""
    out = df.copy()

    if filters.get("type"):
        out = out[out["type"].isin(filters["type"])]

    if filters.get("country"):
        sel = set(filters["country"])
        out = out[out["country_list"].apply(lambda lst: len(sel.intersection(lst)) > 0)]

    if filters.get("genre"):
        sel = set(filters["genre"])
        out = out[out["genres_list"].apply(lambda lst: len(sel.intersection(lst)) > 0)]

    if filters.get("rating"):
        out = out[out["rating"].isin(filters["rating"])]

    if filters.get("director"):
        out = out[out["director"].isin(filters["director"])]

    if filters.get("release_year"):
        lo, hi = filters["release_year"]
        out = out[(out["release_year"] >= lo) & (out["release_year"] <= hi)]

    if filters.get("duration_range") and "duration_value" in out.columns:
        lo, hi = filters["duration_range"]
        out = out[(out["duration_value"] >= lo) & (out["duration_value"] <= hi)]

    return out
