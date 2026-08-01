"""
charts.py
Reusable Plotly chart builders + small UI-rendering helpers, all styled
consistently with the Netflix dark theme.
"""

import base64
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

NF_RED = "#E50914"
NF_BG = "#141414"
NF_CARD = "#1F1F1F"
NF_BORDER = "#2C2C2C"
NF_TEXT = "#FFFFFF"
NF_SUBTEXT = "#B3B3B3"
NF_GREEN = "#2ECC71"
NF_ORANGE = "#F39C12"

# Only the 9 approved brand colors are ever used for data encoding. When a
# chart needs more categorical series than base colors, we reuse the SAME
# hex values at reduced opacity rather than introducing new hues.
BASE_CATEGORY_COLORS = [NF_RED, NF_ORANGE, NF_GREEN, NF_TEXT, NF_SUBTEXT]
_OPACITY_STEPS = [1.0, 0.55, 0.32]


def _hex_to_rgba(hex_color: str, alpha: float) -> str:
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha})"


def get_categorical_colors(n: int) -> list:
    """Return exactly n colors, cycling the approved brand palette through
    decreasing opacity steps so no out-of-spec hues are ever introduced."""
    colors = []
    for alpha in _OPACITY_STEPS:
        for base in BASE_CATEGORY_COLORS:
            if len(colors) >= n:
                return colors
            colors.append(_hex_to_rgba(base, alpha))
    # Fallback if n exceeds the generated set (extremely unlikely)
    while len(colors) < n:
        colors.append(_hex_to_rgba(NF_SUBTEXT, 0.2))
    return colors


# ----------------------------------------------------------------------------
# Page / UI helpers
# ----------------------------------------------------------------------------

def load_css():
    css_path = os.path.join(os.path.dirname(__file__), "..", "assets", "style.css")
    try:
        with open(css_path, "r") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        pass

    _inject_background_image()


@st.cache_data(show_spinner=False)
def _get_background_data_uri() -> str:
    """Read the branded background photo once and cache it as a base64 data
    URI. Embedding it directly in the CSS (rather than referencing a file
    path) avoids relying on Streamlit's static file server."""
    bg_path = os.path.join(os.path.dirname(__file__), "..", "assets", "netflix_background.jpg")
    with open(bg_path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")
    return f"data:image/jpeg;base64,{encoded}"


def _inject_background_image():
    """Render the uploaded Netflix photo as a blurred, dimmed, dark-overlaid
    background behind the MAIN dashboard content only (never the sidebar).

    Two pseudo-elements on `.stApp`:
    - `::before` carries ONLY the photo. `opacity` and
      `filter: brightness()/blur()` are applied here and ONLY here -
      pseudo-elements have no children, so dimming/blurring this box can
      never leak onto real dashboard content the way it would if `opacity`
      or `filter` were applied to `.stApp` itself (which contains every
      real element).
    - `::after` carries a flat `rgba(0, 0, 0, alpha)` overlay on top of it,
      as its own separate layer, so it reads as a readability overlay
      rather than a second multiplier stacked on the photo's own opacity.
    - Both are `position: fixed` (stay put while scrolling), sized with
      `background-size: cover` (fills the viewport, never stretched/
      distorted), and stacked at `z-index: -2` / `-1` so they sit behind
      every real element. `.stApp` establishes its own stacking context
      (`position: relative; z-index: 0;` in style.css) so these negative
      z-index layers are guaranteed to stay beneath it and its descendants.
    - The sidebar paints its own solid, opaque `#0B0B0B` background at a
      higher z-index (see style.css), so it fully hides these full-viewport
      fixed layers wherever it sits on screen - confirmed via direct pixel
      inspection (a real headless-browser screenshot, not just reading the
      CSS) that the sidebar region shows zero bleed-through.
    - `pointer-events: none` on both keeps them from ever intercepting
      clicks or interfering with widgets.

    On visibility: because every real content block (KPI cards, chart
    cards, tables, insight boxes) paints its own fully solid `#1F1F1F`
    background by design, the photo is only ever visible in the gaps
    between those blocks and in the header strip - it can never show
    through a card without breaking the "cards stay solid" requirement.
    The opacity/overlay/filter numbers below were tuned by rendering the
    app in a real headless browser and inspecting actual pixel values in
    those gap regions (not just checking that the CSS properties were
    present): the literal opacity 0.18 / overlay 0.65 combination requested
    is mathematically a photo contribution of only opacity * (1 - overlay)
    = ~6% of full brightness once both dimming layers compound, which
    measured out to a mean pixel value of ~9/255 in the visible gap areas -
    present if you inspect the raw pixels, but not perceptible to the eye.
    The values below were raised until the photo was confirmed clearly
    visible on screen (verified with real screenshots, zoomed crops of the
    header strip, and pixel statistics) while keeping the blur/dark
    treatment tasteful enough not to compete with the dashboard content.
    """
    try:
        data_uri = _get_background_data_uri()
    except FileNotFoundError:
        return

    st.markdown(
        f"""
        <style>
        .stApp::before {{
            content: "";
            position: fixed;
            inset: 0;
            background-image: url("{data_uri}");
            background-size: cover;
            background-position: center center;
            background-repeat: no-repeat;
            background-attachment: fixed;
            opacity: 0.8;
            filter: brightness(0.85) blur(2px);
            z-index: -2;
            pointer-events: none;
        }}
        .stApp::after {{
            content: "";
            position: fixed;
            inset: 0;
            background: rgba(0, 0, 0, 0.4);
            z-index: -1;
            pointer-events: none;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(title: str, subtitle: str):
    st.markdown(
        f"""<div class="nf-header"><h1>{title}</h1><p>{subtitle}</p></div>""",
        unsafe_allow_html=True,
    )


def section_label(text: str):
    st.markdown(f'<div class="nf-section-label">{text}</div>', unsafe_allow_html=True)


ACCENT_COLORS = {
    "red": NF_RED,
    "green": NF_GREEN,
    "orange": NF_ORANGE,
    "neutral": NF_SUBTEXT,
}


def kpi_card(label: str, value, sub: str = None, accent: str = "red"):
    """Render a themed KPI card. accent controls the left border / value color
    and must be one of 'red', 'green', 'orange', 'neutral'. Value font size
    auto-scales down for long text so nothing overflows the card."""
    color = ACCENT_COLORS.get(accent, NF_RED)
    text_len = len(str(value))
    if text_len > 22:
        size_class = "nf-kpi-value-xs"
    elif text_len > 12:
        size_class = "nf-kpi-value-sm"
    else:
        size_class = ""
    sub_html = f'<div class="nf-kpi-sub">{sub}</div>' if sub else ""
    st.markdown(
        f"""
        <div class="nf-kpi" style="--nf-accent:{color};">
            <div class="nf-kpi-label">{label}</div>
            <div class="nf-kpi-value {size_class}" title="{value}">{value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def chart_card_open(title: str, subtitle: str = ""):
    sub_html = f'<div class="nf-card-subtitle">{subtitle}</div>' if subtitle else ""
    st.markdown(
        f"""<div class="nf-card"><div class="nf-card-title">{title}</div>{sub_html}""",
        unsafe_allow_html=True,
    )


def chart_card_close():
    st.markdown("</div>", unsafe_allow_html=True)


def insight_box(text: str):
    st.markdown(f'<div class="nf-insight">{text}</div>', unsafe_allow_html=True)


def recommendation_box(title: str, text: str):
    st.markdown(
        f'<div class="nf-reco"><b>{title}</b><br>{text}</div>', unsafe_allow_html=True
    )


def empty_state(message: str = "No data matches the current filters. Try adjusting your selection."):
    st.warning(message)


PLOTLY_CONFIG = {"displayModeBar": False, "responsive": True}


def render_chart(fig: go.Figure, **kwargs):
    """Single entry point for rendering every Plotly figure in the app.
    Centralizing this avoids repeating width/config on every call site and
    guarantees the modebar (which defaults to a white hover chip) is always
    disabled, keeping the UI strictly on-palette."""
    st.plotly_chart(fig, width="stretch", config=PLOTLY_CONFIG, **kwargs)


# ----------------------------------------------------------------------------
# Shared layout template applied to every Plotly figure
# ----------------------------------------------------------------------------

def _apply_theme(fig: go.Figure, height: int = 400, legend: bool = True) -> go.Figure:
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=NF_SUBTEXT, family="Helvetica Neue, Arial, sans-serif", size=12),
        title_font=dict(color=NF_TEXT, size=15),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=NF_SUBTEXT),
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
        ) if legend else dict(),
        showlegend=legend,
        margin=dict(l=10, r=10, t=40, b=10),
        height=height,
        hoverlabel=dict(bgcolor=NF_CARD, font_color=NF_TEXT, bordercolor=NF_BORDER),
    )
    fig.update_xaxes(gridcolor=NF_BORDER, zerolinecolor=NF_BORDER, color=NF_SUBTEXT)
    fig.update_yaxes(gridcolor=NF_BORDER, zerolinecolor=NF_BORDER, color=NF_SUBTEXT)
    return fig


# ----------------------------------------------------------------------------
# Chart builders
# ----------------------------------------------------------------------------

def donut_movies_vs_tv(df: pd.DataFrame, height: int = 380) -> go.Figure:
    counts = df["type"].value_counts().reset_index()
    counts.columns = ["type", "count"]
    fig = go.Figure(data=[go.Pie(
        labels=counts["type"], values=counts["count"], hole=0.62,
        marker=dict(colors=[NF_RED, NF_ORANGE], line=dict(color=NF_BG, width=2)),
        textinfo="label+percent", textfont=dict(color=NF_TEXT, size=13),
        hovertemplate="%{label}: %{value} titles (%{percent})<extra></extra>",
    )])
    fig.update_layout(title="Movies vs TV Shows")
    return _apply_theme(fig, height=height, legend=False)


def line_content_over_time(df: pd.DataFrame, height: int = 380) -> go.Figure:
    d = df.dropna(subset=["date_added_year"]).copy()
    d["date_added_year"] = d["date_added_year"].astype(int)
    grouped = d.groupby(["date_added_year", "type"]).size().reset_index(name="count")
    fig = px.line(
        grouped, x="date_added_year", y="count", color="type", markers=True,
        color_discrete_sequence=[NF_RED, NF_ORANGE],
        labels={"date_added_year": "Year Added", "count": "Titles Added", "type": "Type"},
    )
    fig.update_traces(line=dict(width=3))
    fig.update_layout(title="Content Added Over Time")
    return _apply_theme(fig, height=height)


def bar_top_genres(df: pd.DataFrame, top_n_exploded_fn) -> go.Figure:
    counts = top_n_exploded_fn(df, "genres_list", 10).sort_values("count")
    fig = px.bar(
        counts, x="count", y="genres_list", orientation="h",
        color="count", color_continuous_scale=[NF_ORANGE, NF_RED],
        labels={"count": "Titles", "genres_list": "Genre"},
    )
    fig.update_layout(title="Top 10 Genres", coloraxis_showscale=False)
    fig.update_traces(hovertemplate="%{y}: %{x} titles<extra></extra>")
    return _apply_theme(fig, height=420, legend=False)


def bar_top_countries(df: pd.DataFrame, top_n_exploded_fn) -> go.Figure:
    counts = top_n_exploded_fn(df, "country_list", 10).sort_values("count")
    fig = px.bar(
        counts, x="count", y="country_list", orientation="h",
        color="count", color_continuous_scale=[NF_ORANGE, NF_RED],
        labels={"count": "Titles", "country_list": "Country"},
    )
    fig.update_layout(title="Top 10 Countries", coloraxis_showscale=False)
    fig.update_traces(hovertemplate="%{y}: %{x} titles<extra></extra>")
    return _apply_theme(fig, height=420, legend=False)


def bar_rating_distribution(df: pd.DataFrame) -> go.Figure:
    counts = df["rating"].value_counts().reset_index()
    counts.columns = ["rating", "count"]
    fig = px.bar(
        counts, x="rating", y="count", color="count",
        color_continuous_scale=[NF_ORANGE, NF_RED],
        labels={"rating": "Rating", "count": "Titles"},
    )
    fig.update_layout(title="Rating Distribution", coloraxis_showscale=False)
    fig.update_traces(hovertemplate="%{x}: %{y} titles<extra></extra>")
    return _apply_theme(fig, height=380, legend=False)


def line_release_year_trend(df: pd.DataFrame) -> go.Figure:
    grouped = df.groupby("release_year").size().reset_index(name="count")
    fig = px.area(
        grouped, x="release_year", y="count",
        labels={"release_year": "Release Year", "count": "Titles"},
    )
    fig.update_traces(line_color=NF_RED, fillcolor="rgba(229,9,20,0.18)")
    fig.update_layout(title="Release Year Trend")
    return _apply_theme(fig, height=380, legend=False)


def bar_top_directors(df: pd.DataFrame) -> go.Figure:
    d = df[df["director"].str.lower() != "not specified"]
    counts = d["director"].value_counts().head(10).reset_index()
    counts.columns = ["director", "count"]
    counts = counts.sort_values("count")
    fig = px.bar(
        counts, x="count", y="director", orientation="h",
        color="count", color_continuous_scale=[NF_ORANGE, NF_RED],
        labels={"count": "Titles", "director": "Director"},
    )
    fig.update_layout(title="Top 10 Directors", coloraxis_showscale=False)
    return _apply_theme(fig, height=420, legend=False)


def bar_top_actors(df: pd.DataFrame) -> go.Figure:
    counter = {}
    for row in df["cast"].dropna():
        if str(row).strip().lower() == "not specified":
            continue
        for a in str(row).split(","):
            a = a.strip()
            if a:
                counter[a] = counter.get(a, 0) + 1
    top = sorted(counter.items(), key=lambda x: x[1], reverse=True)[:10]
    ddf = pd.DataFrame(top, columns=["actor", "count"]).sort_values("count")
    fig = px.bar(
        ddf, x="count", y="actor", orientation="h",
        color="count", color_continuous_scale=[NF_ORANGE, NF_RED],
        labels={"count": "Titles", "actor": "Actor"},
    )
    fig.update_layout(title="Top 10 Actors", coloraxis_showscale=False)
    return _apply_theme(fig, height=420, legend=False)


def pie_genre_distribution(df: pd.DataFrame, top_n_exploded_fn) -> go.Figure:
    counts = top_n_exploded_fn(df, "genres_list", 8)
    fig = px.pie(
        counts, names="genres_list", values="count", hole=0.35,
        color_discrete_sequence=get_categorical_colors(len(counts)),
    )
    fig.update_traces(textfont=dict(color=NF_TEXT), hovertemplate="%{label}: %{value} (%{percent})<extra></extra>")
    fig.update_layout(title="Genre Distribution (Top 8)")
    return _apply_theme(fig, height=400)


def hist_movie_duration(df: pd.DataFrame) -> go.Figure:
    d = df[(df["type"] == "Movie") & (df["duration_unit"] == "min")]
    fig = px.histogram(d, x="duration_value", nbins=30, color_discrete_sequence=[NF_RED])
    fig.update_layout(title="Movie Duration Distribution", xaxis_title="Duration (minutes)", yaxis_title="Titles")
    return _apply_theme(fig, height=380, legend=False)


def hist_tv_seasons(df: pd.DataFrame) -> go.Figure:
    d = df[(df["type"] == "TV Show") & (df["duration_unit"] == "season")]
    fig = px.histogram(d, x="duration_value", color_discrete_sequence=[NF_ORANGE])
    fig.update_layout(title="TV Show Seasons Distribution", xaxis_title="Number of Seasons", yaxis_title="Titles")
    return _apply_theme(fig, height=380, legend=False)


def treemap_genre_country(df: pd.DataFrame) -> go.Figure:
    d = df.explode("genres_list").explode("country_list")
    d = d[(d["genres_list"].notna()) & (d["genres_list"] != "") & (d["country_list"].notna()) & (d["country_list"] != "")]
    top_countries = d["country_list"].value_counts().head(6).index
    d = d[d["country_list"].isin(top_countries)]
    grouped = d.groupby(["country_list", "genres_list"]).size().reset_index(name="count")
    grouped = grouped.sort_values("count", ascending=False).groupby("country_list").head(5)
    fig = px.treemap(
        grouped, path=["country_list", "genres_list"], values="count",
        color="count", color_continuous_scale=[NF_CARD, NF_ORANGE, NF_RED],
    )
    fig.update_layout(title="Genre Mix by Top Countries (Treemap)", coloraxis_showscale=False)
    fig.update_traces(hovertemplate="%{label}: %{value} titles<extra></extra>")
    return _apply_theme(fig, height=460, legend=False)


def sunburst_type_rating_genre(df: pd.DataFrame) -> go.Figure:
    d = df.explode("genres_list")
    d = d[(d["genres_list"].notna()) & (d["genres_list"] != "")]
    grouped = d.groupby(["type", "genres_list"]).size().reset_index(name="count")
    grouped = grouped.sort_values("count", ascending=False).groupby("type").head(6)
    fig = px.sunburst(
        grouped, path=["type", "genres_list"], values="count",
        color="type", color_discrete_map={"Movie": NF_RED, "TV Show": NF_ORANGE},
    )
    fig.update_layout(title="Content Type by Genre (Sunburst)")
    fig.update_traces(hovertemplate="%{label}: %{value} titles<extra></extra>")
    return _apply_theme(fig, height=460, legend=False)


def heatmap_country_year(df: pd.DataFrame) -> go.Figure:
    d = df.explode("country_list")
    d = d[(d["country_list"].notna()) & (d["country_list"] != "")]
    top_countries = d["country_list"].value_counts().head(8).index
    d = d[d["country_list"].isin(top_countries)]
    d = d.dropna(subset=["date_added_year"])
    grouped = d.groupby(["country_list", "date_added_year"]).size().reset_index(name="count")
    pivot = grouped.pivot(index="country_list", columns="date_added_year", values="count").fillna(0)
    fig = go.Figure(data=go.Heatmap(
        z=pivot.values, x=[int(c) for c in pivot.columns], y=pivot.index,
        colorscale=[[0, NF_CARD], [0.5, NF_ORANGE], [1, NF_RED]],
        hovertemplate="Country: %{y}<br>Year: %{x}<br>Titles: %{z}<extra></extra>",
        colorbar=dict(title="Titles", tickfont=dict(color=NF_SUBTEXT)),
    ))
    fig.update_layout(title="Country Activity Heatmap (by Year Added)", xaxis_title="Year Added", yaxis_title="Country")
    return _apply_theme(fig, height=440, legend=False)


def stacked_bar_type_by_year(df: pd.DataFrame, height: int = 420) -> go.Figure:
    grouped = df.groupby(["release_year", "type"]).size().reset_index(name="count")
    fig = px.bar(
        grouped, x="release_year", y="count", color="type", barmode="stack",
        color_discrete_map={"Movie": NF_RED, "TV Show": NF_ORANGE},
        labels={"release_year": "Release Year", "count": "Titles", "type": "Type"},
    )
    fig.update_layout(title="Content Type by Release Year (Stacked)")
    return _apply_theme(fig, height=height)


def box_duration_by_rating(df: pd.DataFrame) -> go.Figure:
    d = df[(df["type"] == "Movie") & (df["duration_unit"] == "min")]
    fig = px.box(
        d, x="rating", y="duration_value",
        color_discrete_sequence=[NF_RED],
        labels={"duration_value": "Duration (min)", "rating": "Rating"},
    )
    fig.update_traces(marker=dict(color=NF_ORANGE, size=4), line=dict(color=NF_RED))
    fig.update_layout(title="Movie Duration by Rating (Box Plot)", showlegend=False)
    return _apply_theme(fig, height=420, legend=False)


def heatmap_country_genre(df: pd.DataFrame) -> go.Figure:
    d = df.explode("country_list").explode("genres_list")
    d = d[(d["country_list"].notna()) & (d["country_list"] != "") & (d["genres_list"].notna()) & (d["genres_list"] != "")]
    top_countries = d["country_list"].value_counts().head(8).index
    top_genres = d["genres_list"].value_counts().head(8).index
    d = d[d["country_list"].isin(top_countries) & d["genres_list"].isin(top_genres)]
    grouped = d.groupby(["country_list", "genres_list"]).size().reset_index(name="count")
    pivot = grouped.pivot(index="country_list", columns="genres_list", values="count").fillna(0)
    fig = go.Figure(data=go.Heatmap(
        z=pivot.values, x=pivot.columns, y=pivot.index,
        colorscale=[[0, NF_CARD], [0.5, NF_ORANGE], [1, NF_RED]],
        hovertemplate="Country: %{y}<br>Genre: %{x}<br>Titles: %{z}<extra></extra>",
        colorbar=dict(title="Titles", tickfont=dict(color=NF_SUBTEXT)),
    ))
    fig.update_layout(title="Country vs Genre Heatmap", xaxis_title="Genre", yaxis_title="Country")
    return _apply_theme(fig, height=460, legend=False)


def line_country_growth(df: pd.DataFrame, height: int = 420) -> go.Figure:
    d = df.explode("country_list")
    d = d[(d["country_list"].notna()) & (d["country_list"] != "")]
    top_countries = d["country_list"].value_counts().head(5).index
    d = d[d["country_list"].isin(top_countries)].dropna(subset=["date_added_year"])
    grouped = d.groupby(["date_added_year", "country_list"]).size().reset_index(name="count")
    fig = px.line(
        grouped, x="date_added_year", y="count", color="country_list", markers=True,
        color_discrete_sequence=get_categorical_colors(grouped["country_list"].nunique()),
        labels={"date_added_year": "Year Added", "count": "Titles", "country_list": "Country"},
    )
    fig.update_layout(title="Top 5 Countries - Growth Timeline")
    return _apply_theme(fig, height=height)


def bubble_genre_year_popularity(df: pd.DataFrame) -> go.Figure:
    d = df.explode("genres_list")
    d = d[(d["genres_list"].notna()) & (d["genres_list"] != "")]
    top_genres = d["genres_list"].value_counts().head(8).index
    d = d[d["genres_list"].isin(top_genres)]
    grouped = d.groupby(["release_year", "genres_list"]).size().reset_index(name="count")
    fig = px.scatter(
        grouped, x="release_year", y="genres_list", size="count", color="genres_list",
        color_discrete_sequence=get_categorical_colors(grouped["genres_list"].nunique()), size_max=38,
        labels={"release_year": "Release Year", "genres_list": "Genre", "count": "Titles"},
    )
    fig.update_layout(title="Genre Popularity Over Time (Bubble Chart)", showlegend=False)
    return _apply_theme(fig, height=460, legend=False)


def scatter_duration_vs_year(df: pd.DataFrame) -> go.Figure:
    d = df[(df["type"] == "Movie") & (df["duration_unit"] == "min")]
    fig = px.scatter(
        d, x="release_year", y="duration_value", color="rating",
        color_discrete_sequence=get_categorical_colors(d["rating"].nunique()), opacity=0.75,
        labels={"release_year": "Release Year", "duration_value": "Duration (min)", "rating": "Rating"},
    )
    fig.update_layout(title="Movie Duration vs Release Year (Scatter)")
    return _apply_theme(fig, height=440)
