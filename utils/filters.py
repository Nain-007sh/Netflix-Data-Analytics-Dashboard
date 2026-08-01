"""
filters.py
Renders the premium sidebar: branding block, page navigation, and
interactive filters. Every filter writes into st.session_state so it
persists across pages, and every chart/KPI downstream reads the same
filtered dataframe.
"""

import streamlit as st
from utils.loader import get_filter_options, apply_filters

DEFAULTS = {
    "f_type": [],
    "f_country": [],
    "f_genre": [],
    "f_rating": [],
    "f_director": [],
    "f_release_year": None,
    "f_duration": None,
}

# (display label, target path, page key)
NAV_ITEMS = [
    ("Executive Overview", "/", "overview"),
    ("Content Analysis", "/Content_Analysis", "content"),
    ("Business Insights", "/Business_Insights", "business"),
]


def _init_state(options):
    if "filters_initialized" not in st.session_state:
        for k, v in DEFAULTS.items():
            st.session_state[k] = v
        st.session_state["f_release_year"] = options["release_year"]
        st.session_state["filters_initialized"] = True


def _reset_filters():
    """Callback for the Reset Filters button. Must run as an on_click
    callback (not inline after the widgets are instantiated) because
    Streamlit forbids writing to session_state for a widget key once that
    widget has already been created earlier in the current script run.
    Callbacks execute before the script reruns from the top, so the widgets
    below read these values fresh on the next pass - no manual st.rerun()
    needed either, since Streamlit already reruns after any widget event."""
    options = st.session_state["_filter_options"]
    for k, v in DEFAULTS.items():
        st.session_state[k] = v
    st.session_state["f_release_year"] = options["release_year"]


def _render_branding():
    st.markdown(
        """
        <div class="nf-brand">
            <div class="nf-brand-row">
                <div class="nf-brand-logo">N</div>
                <div class="nf-brand-name">NETFLIX</div>
            </div>
            <div class="nf-brand-sub">Analytics Intelligence Suite</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_nav(current_page: str):
    st.markdown('<div class="nf-sidebar-heading">Navigation</div>', unsafe_allow_html=True)
    links = "".join(
        f'<a class="nf-nav-item{" active" if key == current_page else ""}" '
        f'href="{path}" target="_self">{label}</a>'
        for label, path, key in NAV_ITEMS
    )
    st.markdown(f'<div class="nf-nav">{links}</div>', unsafe_allow_html=True)


def render_sidebar(df, current_page: str = "overview"):
    """Render sidebar UI and return the currently-filtered dataframe + filters dict.

    current_page must be one of 'overview', 'content', 'business' and is used
    only to highlight the active item in the navigation menu.
    """
    options = get_filter_options(df)
    st.session_state["_filter_options"] = options
    _init_state(options)

    with st.sidebar:
        _render_branding()
        _render_nav(current_page)

        st.markdown('<div class="nf-sidebar-heading">Filters</div>', unsafe_allow_html=True)

        st.multiselect("Content Type", options["type"], key="f_type")
        st.multiselect("Country", options["country"], key="f_country")
        st.multiselect("Genre", options["genre"], key="f_genre")
        st.multiselect("Rating", options["rating"], key="f_rating")
        st.multiselect("Director", options["director"], key="f_director")

        lo, hi = options["release_year"]
        if lo < hi:
            st.slider("Release Year", min_value=lo, max_value=hi, key="f_release_year")

        st.markdown('<hr class="nf-sidebar-divider">', unsafe_allow_html=True)
        st.button("Reset Filters", width="stretch", on_click=_reset_filters)

        st.markdown('<hr class="nf-sidebar-divider">', unsafe_allow_html=True)
        st.markdown(
            f'<div class="nf-sidebar-caption">Dataset: {len(df):,} total titles</div>',
            unsafe_allow_html=True,
        )

    filters = {
        "type": st.session_state["f_type"],
        "country": st.session_state["f_country"],
        "genre": st.session_state["f_genre"],
        "rating": st.session_state["f_rating"],
        "director": st.session_state["f_director"],
        "release_year": st.session_state["f_release_year"],
    }

    filtered_df = apply_filters(df, filters)
    return filtered_df, filters
