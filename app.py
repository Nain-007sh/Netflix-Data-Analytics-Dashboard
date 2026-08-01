"""
app.py — Netflix Analytics Dashboard
Page 1: Executive Overview

Entry point of the Streamlit multipage app. Also serves as the
"Executive Overview" page (KPIs + high-level trend charts).
"""

import streamlit as st
from utils.loader import load_data
from utils.filters import render_sidebar
from utils.metrics import kpi_overview, top_n_exploded
from utils import charts as C

# ----------------------------------------------------------------------------
# Page config (must be first Streamlit call)
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Netflix Analytics | Executive Overview",
    layout="wide",
    initial_sidebar_state="expanded",
)

C.load_css()

# ----------------------------------------------------------------------------
# Data + Sidebar filters
# ----------------------------------------------------------------------------
try:
    raw_df = load_data()
except Exception as e:
    st.error(f"Could not load dataset: {e}")
    st.stop()

df, active_filters = render_sidebar(raw_df, current_page="overview")

# ----------------------------------------------------------------------------
# Header
# ----------------------------------------------------------------------------
C.page_header(
    "Executive Overview",
    "Comprehensive overview of Netflix content, trends, and key business metrics.",
)

if df.empty:
    C.empty_state()
    st.stop()

# ----------------------------------------------------------------------------
# KPI Row
# ----------------------------------------------------------------------------
k = kpi_overview(df)

C.section_label("Key Performance Indicators")
c1, c2, c3, c4 = st.columns(4)
with c1:
    C.kpi_card("Total Titles", f"{k['total_titles']:,}", accent="red")
with c2:
    C.kpi_card("Movies", f"{k['movies']:,}", accent="orange")
with c3:
    C.kpi_card("TV Shows", f"{k['tv_shows']:,}", accent="orange")
with c4:
    C.kpi_card("Countries", f"{k['countries']:,}", accent="green")

c5, c6, c7, c8 = st.columns(4)
with c5:
    C.kpi_card("Genres", f"{k['genres']:,}", accent="green")
with c6:
    C.kpi_card("Avg Release Year", f"{int(k['avg_release_year'])}", accent="neutral")
with c7:
    C.kpi_card("Latest Release Year", f"{k['latest_release_year']}", accent="neutral")
with c8:
    C.kpi_card("Most Common Rating", f"{k['most_common_rating']}", accent="red")

st.markdown("<div style='height:0.4rem'></div>", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Charts
# ----------------------------------------------------------------------------
C.section_label("Content Composition and Trends")

col1, col2 = st.columns([1, 1.4])

with col1:
    C.chart_card_open("Movies vs TV Shows", "Share of catalog by content type")
    C.render_chart(C.donut_movies_vs_tv(df))
    movie_pct = round(k["movies"] / k["total_titles"] * 100, 1) if k["total_titles"] else 0
    C.insight_box(
        f"<b>Key Insight:</b> Movies make up {movie_pct}% of the catalog. "
        f"<b>Business Interpretation:</b> Netflix's library leans movie-heavy, but TV Shows drive recurring engagement. "
        f"<b>Why it matters:</b> Content-mix balance directly informs acquisition and production budget allocation."
    )
    C.chart_card_close()

with col2:
    C.chart_card_open("Content Added Over Time", "Titles added to the platform by year")
    C.render_chart(C.line_content_over_time(df))
    C.insight_box(
        "<b>Key Insight:</b> Content acquisition accelerated sharply in the late 2010s before leveling off. "
        "<b>Business Interpretation:</b> This mirrors Netflix's global expansion and original-content investment phase. "
        "<b>Why it matters:</b> Understanding acquisition velocity helps forecast content-budget needs and catalog freshness."
    )
    C.chart_card_close()

col3, col4 = st.columns(2)

with col3:
    C.chart_card_open("Top Genres", "Most frequent genres across the catalog")
    C.render_chart(C.bar_top_genres(df, top_n_exploded))
    top_genres = top_n_exploded(df, "genres_list", 1)
    top_genre_name = top_genres.iloc[0]["genres_list"] if not top_genres.empty else "N/A"
    C.insight_box(
        f"<b>Key Insight:</b> '{top_genre_name}' leads the catalog in title count. "
        f"<b>Business Interpretation:</b> Genre concentration signals where subscriber demand and content supply are best matched. "
        f"<b>Why it matters:</b> Guides where to double down on licensing vs. originals."
    )
    C.chart_card_close()

with col4:
    C.chart_card_open("Top Countries", "Leading content-producing countries")
    C.render_chart(C.bar_top_countries(df, top_n_exploded))
    top_countries = top_n_exploded(df, "country_list", 1)
    top_country_name = top_countries.iloc[0]["country_list"] if not top_countries.empty else "N/A"
    C.insight_box(
        f"<b>Key Insight:</b> {top_country_name} contributes the largest share of titles. "
        f"<b>Business Interpretation:</b> Reflects where Netflix has invested most heavily in local content pipelines. "
        f"<b>Why it matters:</b> Highlights markets ripe for further regional investment or under-served white space."
    )
    C.chart_card_close()

col5, col6 = st.columns(2)

with col5:
    C.chart_card_open("Rating Distribution", "Content split by maturity rating")
    C.render_chart(C.bar_rating_distribution(df))
    C.insight_box(
        f"<b>Key Insight:</b> {k['most_common_rating']} is the most common rating in the current selection. "
        "<b>Business Interpretation:</b> Rating mix reflects the platform's core audience skew (mature vs. family). "
        "<b>Why it matters:</b> Informs content-acquisition strategy for family vs. adult-oriented growth segments."
    )
    C.chart_card_close()

with col6:
    C.chart_card_open("Release Year Trend", "Titles by original release year")
    C.render_chart(C.line_release_year_trend(df))
    C.insight_box(
        "<b>Key Insight:</b> The catalog is dominated by recently-released content (last decade). "
        "<b>Business Interpretation:</b> Netflix prioritizes fresh, contemporary content over deep-catalog classics. "
        "<b>Why it matters:</b> A recency-skewed library supports retention but may leave nostalgia-driven demand unmet."
    )
    C.chart_card_close()

st.caption("Netflix Analytics Dashboard  |  Executive Overview  |  Data reflects current filter selection")
