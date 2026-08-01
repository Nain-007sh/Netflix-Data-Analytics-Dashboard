"""
metrics.py
Reusable KPI computation helpers shared across pages.
"""

import pandas as pd


def safe_mode(series: pd.Series, default="N/A"):
    series = series.dropna()
    if series.empty:
        return default
    m = series.mode()
    return m.iloc[0] if not m.empty else default


def count_unique_exploded(df: pd.DataFrame, list_col: str) -> int:
    if list_col not in df.columns or df.empty:
        return 0
    values = {v for lst in df[list_col] for v in lst}
    return len(values)


def top_n_exploded(df: pd.DataFrame, list_col: str, n: int = 10) -> pd.DataFrame:
    if list_col not in df.columns or df.empty:
        return pd.DataFrame(columns=[list_col, "count"])
    exploded = df.explode(list_col)
    exploded = exploded[exploded[list_col].notna() & (exploded[list_col] != "")]
    counts = exploded[list_col].value_counts().head(n).reset_index()
    counts.columns = [list_col, "count"]
    return counts


def kpi_overview(df: pd.DataFrame) -> dict:
    movies = df[df["type"] == "Movie"] if "type" in df else df.iloc[0:0]
    tv = df[df["type"] == "TV Show"] if "type" in df else df.iloc[0:0]

    return {
        "total_titles": len(df),
        "movies": len(movies),
        "tv_shows": len(tv),
        "countries": count_unique_exploded(df, "country_list"),
        "genres": count_unique_exploded(df, "genres_list"),
        "avg_release_year": round(df["release_year"].mean(), 0) if len(df) else 0,
        "latest_release_year": int(df["release_year"].max()) if len(df) else 0,
        "most_common_rating": safe_mode(df["rating"]) if "rating" in df else "N/A",
    }


def kpi_content_analysis(df: pd.DataFrame) -> dict:
    movies = df[df["type"] == "Movie"] if "type" in df else df.iloc[0:0]
    tv = df[df["type"] == "TV Show"] if "type" in df else df.iloc[0:0]

    avg_movie_duration = (
        movies.loc[movies["duration_unit"] == "min", "duration_value"].mean()
        if "duration_unit" in movies.columns else float("nan")
    )
    avg_tv_seasons = (
        tv.loc[tv["duration_unit"] == "season", "duration_value"].mean()
        if "duration_unit" in tv.columns else float("nan")
    )

    real_directors = df.loc[df["director"].str.lower() != "not specified", "director"] \
        if "director" in df.columns else pd.Series(dtype=str)

    unique_actors = set()
    if "cast" in df.columns:
        for row in df["cast"].dropna():
            if str(row).strip().lower() == "not specified":
                continue
            unique_actors.update(a.strip() for a in str(row).split(",") if a.strip())

    top_country = "N/A"
    if "country_list" in df.columns:
        exploded = df.explode("country_list")
        exploded = exploded[exploded["country_list"].notna() & (exploded["country_list"] != "")]
        if not exploded.empty:
            top_country = exploded["country_list"].value_counts().idxmax()

    return {
        "avg_movie_duration": round(avg_movie_duration, 0) if pd.notna(avg_movie_duration) else 0,
        "avg_tv_seasons": round(avg_tv_seasons, 1) if pd.notna(avg_tv_seasons) else 0,
        "unique_directors": real_directors.nunique() if not real_directors.empty else 0,
        "unique_actors": len(unique_actors),
        "top_country": top_country,
    }


def kpi_business_insights(df: pd.DataFrame) -> dict:
    top_genre = top_n_exploded(df, "genres_list", 1)
    top_genre_name = top_genre.iloc[0]["genres_list"] if not top_genre.empty else "N/A"

    top_country = top_n_exploded(df, "country_list", 1)
    top_country_name = top_country.iloc[0]["country_list"] if not top_country.empty else "N/A"

    oldest = df.loc[df["release_year"].idxmin(), "title"] if len(df) else "N/A"
    oldest_year = int(df["release_year"].min()) if len(df) else 0
    newest = df.loc[df["release_year"].idxmax(), "title"] if len(df) else "N/A"
    newest_year = int(df["release_year"].max()) if len(df) else 0

    return {
        "top_genre": top_genre_name,
        "top_country": top_country_name,
        "oldest_content": f"{oldest} ({oldest_year})" if len(df) else "N/A",
        "newest_content": f"{newest} ({newest_year})" if len(df) else "N/A",
        "most_frequent_rating": safe_mode(df["rating"]) if "rating" in df else "N/A",
    }
