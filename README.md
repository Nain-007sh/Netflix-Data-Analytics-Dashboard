# Netflix Analytics Dashboard

A premium, enterprise-style Netflix Analytics Dashboard built with **Streamlit + Plotly**, designed to look and feel like a real business-intelligence product — perfect for portfolios, LinkedIn, internships, freelancing, and client demos.

![Python](https://img.shields.io/badge/Python-3.9+-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red) ![Plotly](https://img.shields.io/badge/Plotly-5.18+-orange)

---

## Features

- **Netflix-inspired dark UI** — custom CSS theme built strictly from the 9 approved brand colors, glass/shadow cards, hover effects
- **No emojis anywhere** — enterprise BI look throughout titles, sidebar, KPIs, buttons, charts, and text
- **3 full pages**: Executive Overview · Content Analysis · Business Insights
- **Global interactive filters** (type, country, genre, rating, director, release year) that live-update every KPI and chart across all pages via `st.session_state`
- **20+ Plotly visualizations**: donut, line, bar, treemap, sunburst, heatmap, stacked bar, box plot, bubble chart, scatter plot — every categorical chart is colored using only the approved palette (extra series reuse the same hex values at reduced opacity rather than introducing new hues)
- **Business-style insight callouts** under every chart (Key Insight / Business Interpretation / Why it matters)
- **Executive summary & actionable recommendations panel**
- **Interactive, filterable data table**
- Cached data loading (`st.cache_data`) with hashable tuple columns (no cache-hasher warnings) and modular, reusable code

## Verified

- `streamlit run app.py` starts cleanly with no exceptions or warnings in the log
- All three pages (`app.py`, `pages/2_Content_Analysis.py`, `pages/3_Business_Insights.py`) load and return successfully
- Every chart builder was exercised end-to-end against the full dataset
- Every color used across all charts was checked against the 9 approved brand hex values (only exact matches or same-hue opacity variants are present)

## Project Structure

```
Netflix_Dashboard/
├── app.py                        # Entry point — Page 1: Executive Overview
├── pages/
│   ├── 2_Content_Analysis.py     # Page 2
│   └── 3_Business_Insights.py    # Page 3
├── data/
│   └── netflix_cleaned.csv
├── utils/
│   ├── loader.py                 # Data loading, caching, filtering
│   ├── filters.py                # Sidebar UI + filter state
│   ├── charts.py                 # Plotly chart builders + UI helpers
│   └── metrics.py                # KPI calculations
├── assets/
│   └── style.css                 # Netflix dark theme
├── requirements.txt
└── README.md
```

> Note: the sidebar logo is rendered as a styled text wordmark ("NETFLIX") in CSS rather than an image file, so no `assets/netflix_logo.png` is required — drop one in and reference it with `st.sidebar.image()` if you'd prefer a graphic logo.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open the URL Streamlit prints (typically `http://localhost:8501`).

## Dataset

Expects a cleaned Netflix dataset at `data/netflix_cleaned.csv` with columns such as:
`show_id, type, title, director, cast, country, primary_country, country_list, date_added, date_added_year, date_added_month, release_year, rating, duration, duration_value, duration_unit, listed_in, genres_list, primary_genre, description`.

`country_list` and `genres_list` are stringified Python lists (e.g. `"['United States']"`) and are parsed automatically at load time.

## Theme reference

| Token | Hex |
|---|---|
| Primary | `#E50914` |
| Background | `#141414` |
| Sidebar | `#0B0B0B` |
| Card | `#1F1F1F` |
| Border | `#2C2C2C` |
| Text | `#FFFFFF` |
| Secondary text | `#B3B3B3` |
| Accent green | `#2ECC71` |
| Accent orange | `#F39C12` |

## Tech Stack

Python · Streamlit · Pandas · NumPy · Plotly Express · Plotly Graph Objects
