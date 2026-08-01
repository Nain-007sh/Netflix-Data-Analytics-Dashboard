"""
Page 3: Business Insights
Strategic insights, cross-dimensional analysis, and executive recommendations.
"""

import streamlit as st
from utils.loader import load_data
from utils.filters import render_sidebar
from utils.metrics import kpi_business_insights
from utils import charts as C

st.set_page_config(
    page_title="Netflix Analytics | Business Insights",
    layout="wide",
    initial_sidebar_state="expanded",
)

C.load_css()

try:
    raw_df = load_data()
except Exception as e:
    st.error(f"Could not load dataset: {e}")
    st.stop()

df, active_filters = render_sidebar(raw_df, current_page="business")

C.page_header(
    "Business Insights",
    "Strategic insights, trends, recommendations, and executive summary.",
)

if df.empty:
    C.empty_state()
    st.stop()

# ----------------------------------------------------------------------------
# KPI Row
# ----------------------------------------------------------------------------
k = kpi_business_insights(df)

C.section_label("Strategic KPIs")
c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    C.kpi_card("Most Popular Genre", f"{k['top_genre']}", accent="red")
with c2:
    C.kpi_card("Most Active Country", f"{k['top_country']}", accent="orange")
with c3:
    C.kpi_card("Oldest Content", f"{k['oldest_content']}", accent="neutral")
with c4:
    C.kpi_card("Newest Content", f"{k['newest_content']}", accent="green")
with c5:
    C.kpi_card("Most Frequent Rating", f"{k['most_frequent_rating']}", accent="red")

st.markdown("<div style='height:0.4rem'></div>", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Charts
# ----------------------------------------------------------------------------
C.section_label("Cross-Dimensional Analysis")

col1, col2 = st.columns(2)
with col1:
    C.chart_card_open("Country vs Genre", "Heatmap of title concentration across top countries and genres")
    C.render_chart(C.heatmap_country_genre(df))
    C.insight_box(
        "<b>Key Insight:</b> Certain country-genre pairings show unusually high concentration. "
        "<b>Business Interpretation:</b> These pairings represent proven, repeatable content formulas. "
        "<b>Why it matters:</b> A strong basis for prioritizing future co-productions and licensing deals."
    )
    C.chart_card_close()

with col2:
    C.chart_card_open("Year vs Content Type", "Stacked distribution of Movies vs TV Shows by release year")
    C.render_chart(C.stacked_bar_type_by_year(df, height=460))
    C.insight_box(
        "<b>Key Insight:</b> The Movie-to-TV Show ratio has shifted measurably across recent release years. "
        "<b>Business Interpretation:</b> Confirms an evolving content-format strategy over time. "
        "<b>Why it matters:</b> Supports longer-term slate planning aligned with viewer format preferences."
    )
    C.chart_card_close()

col3, col4 = st.columns(2)
with col3:
    C.chart_card_open("Top Countries Growth Timeline", "Year-over-year content additions for the top 5 countries")
    C.render_chart(C.line_country_growth(df, height=460))
    C.insight_box(
        "<b>Key Insight:</b> Growth trajectories diverge sharply between established and emerging content markets. "
        "<b>Business Interpretation:</b> Some markets are decelerating while others are still scaling up. "
        "<b>Why it matters:</b> Guides where to reallocate regional content budgets going forward."
    )
    C.chart_card_close()

with col4:
    C.chart_card_open("Rating by Genre", "Bubble chart of genre popularity across release years")
    C.render_chart(C.bubble_genre_year_popularity(df))
    C.insight_box(
        "<b>Key Insight:</b> Bubble size reveals which genres surged in specific release-year windows. "
        "<b>Business Interpretation:</b> Highlights genre trends that may be cyclical versus structurally growing. "
        "<b>Why it matters:</b> Useful for timing new genre investments to ride emerging demand waves."
    )
    C.chart_card_close()

C.chart_card_open("Movie Duration vs Release Year", "Scatter plot colored by content rating")
C.render_chart(C.scatter_duration_vs_year(df))
C.insight_box(
    "<b>Key Insight:</b> Runtime patterns have stayed relatively stable across decades, with a mild recent variance increase. "
    "<b>Business Interpretation:</b> Suggests format conventions are durable even as content volume has scaled up. "
    "<b>Why it matters:</b> Reduces risk in runtime-planning assumptions for new commissioned films."
)
C.chart_card_close()

# ----------------------------------------------------------------------------
# Data table
# ----------------------------------------------------------------------------
C.section_label("Interactive Data Table")
with st.expander("View filtered raw data", expanded=False):
    display_cols = [c for c in [
        "title", "type", "director", "primary_country", "release_year",
        "rating", "duration", "primary_genre", "date_added"
    ] if c in df.columns]
    st.dataframe(df[display_cols], width="stretch", height=380)
    st.caption(f"Showing {len(df):,} filtered titles")

st.markdown("<div style='height:0.4rem'></div>", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Recommendations / Summary panels
# ----------------------------------------------------------------------------
C.section_label("Executive Summary and Recommendations")

movies_n = len(df[df["type"] == "Movie"])
movie_share = round(movies_n / len(df) * 100, 1) if len(df) else 0

col_a, col_b = st.columns(2)

with col_a:
    C.chart_card_open("Business Summary", "")
    st.markdown(
        f"""
        <div class="nf-insight">
        The filtered catalog contains <b>{len(df):,} titles</b> - {movie_share}% Movies and
        {100-movie_share:.1f}% TV Shows - spanning <b>{k['top_country']}</b> as the most active
        market and <b>{k['top_genre']}</b> as the leading genre. Content skews toward recent
        releases, and the rating profile is anchored around <b>{k['most_frequent_rating']}</b>.
        </div>
        """,
        unsafe_allow_html=True,
    )
    C.chart_card_close()

with col_b:
    C.chart_card_open("Executive Summary", "")
    st.markdown(
        """
        <div class="nf-insight">
        Catalog composition and country/genre concentration suggest a maturing content strategy
        with clear regional and genre anchors. The shift toward TV Shows in recent release years,
        combined with concentrated country-genre pairings, indicates a deliberate move toward
        serialized, regionally-tailored content designed to drive retention.
        </div>
        """,
        unsafe_allow_html=True,
    )
    C.chart_card_close()

C.chart_card_open("Actionable Recommendations", "Data-driven next steps for content strategy")
C.recommendation_box(
    "1. Double down on proven country-genre pairings",
    f"Concentration patterns show {k['top_country']} and {k['top_genre']} as a strong, repeatable combination - "
    "prioritize co-productions and licensing in these areas for reliable audience fit."
)
C.recommendation_box(
    "2. Invest further in serialized TV content",
    "The rising share of TV Shows in recent release years reflects strong platform and audience alignment "
    "with episodic, binge-friendly formats - a good candidate for continued budget growth."
)
C.recommendation_box(
    "3. Expand under-represented genres and markets",
    "Genres and countries outside the top tier represent white space - targeted pilot investments could "
    "diversify the catalog and capture underserved subscriber segments."
)
C.recommendation_box(
    "4. Monitor content-addition velocity by region",
    "Growth-timeline divergence across top countries suggests some markets are decelerating - "
    "revisit regional content budgets annually against these trends to avoid over- or under-investment."
)
C.chart_card_close()

st.caption("Netflix Analytics Dashboard  |  Business Insights  |  Data reflects current filter selection")
