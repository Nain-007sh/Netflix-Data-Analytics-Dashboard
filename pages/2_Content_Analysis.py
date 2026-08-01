"""
Page 2: Content Analysis
Deep dive into genres, directors, actors, countries, and duration patterns.
"""

import streamlit as st
from utils.loader import load_data
from utils.filters import render_sidebar
from utils.metrics import kpi_content_analysis, top_n_exploded
from utils import charts as C

st.set_page_config(
    page_title="Netflix Analytics | Content Analysis",
    layout="wide",
    initial_sidebar_state="expanded",
)

C.load_css()

try:
    raw_df = load_data()
except Exception as e:
    st.error(f"Could not load dataset: {e}")
    st.stop()

df, active_filters = render_sidebar(raw_df, current_page="content")

C.page_header(
    "Content Analysis",
    "Explore genres, directors, countries, duration, and content distribution.",
)

if df.empty:
    C.empty_state()
    st.stop()

# ----------------------------------------------------------------------------
# KPI Row
# ----------------------------------------------------------------------------
k = kpi_content_analysis(df)

C.section_label("Content-Level KPIs")
c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    C.kpi_card("Avg Movie Duration", f"{int(k['avg_movie_duration'])} min", accent="red")
with c2:
    C.kpi_card("Avg TV Seasons", f"{k['avg_tv_seasons']}", accent="orange")
with c3:
    C.kpi_card("Unique Directors", f"{k['unique_directors']:,}", accent="green")
with c4:
    C.kpi_card("Unique Actors", f"{k['unique_actors']:,}", accent="green")
with c5:
    C.kpi_card("Top Producing Country", f"{k['top_country']}", accent="neutral")

st.markdown("<div style='height:0.4rem'></div>", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Tabs for organization
# ----------------------------------------------------------------------------
tab1, tab2, tab3 = st.tabs(["People and Genres", "Duration Patterns", "Structural Breakdown"])

with tab1:
    col1, col2 = st.columns(2)
    with col1:
        C.chart_card_open("Top Directors", "Directors with the most titles on the platform")
        C.render_chart(C.bar_top_directors(df))
        C.insight_box(
            "<b>Key Insight:</b> A small group of prolific directors account for a disproportionate share of titles. "
            "<b>Business Interpretation:</b> Signals key creative relationships Netflix has invested in repeatedly. "
            "<b>Why it matters:</b> These directors represent high-value retention/renewal targets for future deals."
        )
        with st.expander("Chart details"):
            st.write("Legend: bar color intensity encodes title count. Hover shows director name and exact count.")
        C.chart_card_close()

    with col2:
        C.chart_card_open("Top Actors", "Most frequently credited cast members")
        C.render_chart(C.bar_top_actors(df))
        C.insight_box(
            "<b>Key Insight:</b> Certain actors recur across many titles, often within regional content hubs. "
            "<b>Business Interpretation:</b> Reflects star-power concentration used to anchor local content strategy. "
            "<b>Why it matters:</b> Useful for talent-relationship planning and marketing co-promotion."
        )
        with st.expander("Chart details"):
            st.write("Legend: bar color intensity encodes title count. Hover shows actor name and exact count.")
        C.chart_card_close()

    C.chart_card_open("Genre Distribution", "Share of top genres across the filtered catalog")
    C.render_chart(C.pie_genre_distribution(df, top_n_exploded))
    C.insight_box(
        "<b>Key Insight:</b> A handful of genres dominate the overall content mix. "
        "<b>Business Interpretation:</b> Indicates where the platform's editorial identity is strongest. "
        "<b>Why it matters:</b> Helps balance investment between core genres and emerging/under-represented ones."
    )
    C.chart_card_close()

with tab2:
    col1, col2 = st.columns(2)
    with col1:
        C.chart_card_open("Movie Duration Distribution", "Spread of movie runtimes (minutes)")
        C.render_chart(C.hist_movie_duration(df))
        C.insight_box(
            "<b>Key Insight:</b> Most movies cluster around a standard 90-120 minute runtime. "
            "<b>Business Interpretation:</b> Confirms alignment with conventional theatrical/streaming pacing norms. "
            "<b>Why it matters:</b> Outliers (very short/long films) may signal niche content worth separate curation."
        )
        C.chart_card_close()

    with col2:
        C.chart_card_open("TV Show Seasons Distribution", "Spread of season counts per show")
        C.render_chart(C.hist_tv_seasons(df))
        C.insight_box(
            "<b>Key Insight:</b> The vast majority of TV shows have only 1-2 seasons. "
            "<b>Business Interpretation:</b> Suggests a portfolio strategy favoring breadth of shows over long-running series. "
            "<b>Why it matters:</b> Long-running, multi-season hits are rarer and may deserve targeted renewal investment."
        )
        C.chart_card_close()

    C.chart_card_open("Movie Duration by Rating", "Box plot comparing runtime distribution across ratings")
    C.render_chart(C.box_duration_by_rating(df))
    C.insight_box(
        "<b>Key Insight:</b> Runtime medians vary noticeably by content rating. "
        "<b>Business Interpretation:</b> Mature-rated films tend to run longer than family-oriented titles. "
        "<b>Why it matters:</b> Useful when setting runtime expectations for new content commissioning by rating tier."
    )
    C.chart_card_close()

with tab3:
    col1, col2 = st.columns(2)
    with col1:
        C.chart_card_open("Genre Mix by Top Countries", "Treemap of leading genres within each top country")
        C.render_chart(C.treemap_genre_country(df))
        C.insight_box(
            "<b>Key Insight:</b> Genre preferences vary meaningfully by producing country. "
            "<b>Business Interpretation:</b> Confirms the value of localized content strategy rather than one-size-fits-all. "
            "<b>Why it matters:</b> Supports region-specific greenlighting decisions."
        )
        C.chart_card_close()

    with col2:
        C.chart_card_open("Content Type by Genre", "Sunburst of genre split within Movies vs TV Shows")
        C.render_chart(C.sunburst_type_rating_genre(df))
        C.insight_box(
            "<b>Key Insight:</b> Movies and TV Shows favor a different genre mix. "
            "<b>Business Interpretation:</b> Reflects how storytelling format shapes genre viability (e.g., documentaries skew movie-heavy). "
            "<b>Why it matters:</b> Helps match new content formats to their most successful genre pairing."
        )
        C.chart_card_close()

    C.chart_card_open("Country Activity Heatmap", "Titles added per top country, by year")
    C.render_chart(C.heatmap_country_year(df))
    C.insight_box(
        "<b>Key Insight:</b> Content-addition intensity by country shifts significantly year over year. "
        "<b>Business Interpretation:</b> Tracks the rollout of regional content investment waves. "
        "<b>Why it matters:</b> Identifies markets currently in an active growth phase versus a mature/steady state."
    )
    C.chart_card_close()

    C.chart_card_open("Content Type by Release Year", "Stacked view of Movies vs TV Shows over time")
    C.render_chart(C.stacked_bar_type_by_year(df))
    C.insight_box(
        "<b>Key Insight:</b> TV Shows' share of new releases has grown relative to Movies in recent years. "
        "<b>Business Interpretation:</b> Reflects the industry-wide pivot toward serialized, binge-friendly content. "
        "<b>Why it matters:</b> Signals where future content-budget growth is likely to be weighted."
    )
    C.chart_card_close()

st.caption("Netflix Analytics Dashboard  |  Content Analysis  |  Data reflects current filter selection")
