import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import os

st.set_page_config(page_title="Netflix Content Dashboard", layout="wide", page_icon="🎬")

# Netflix color palette (Light Mode)
NETFLIX_RED = "#E50914"
BG_LIGHT = "#F5F5F5"
CARD_BG = "#FFFFFF"
SIDEBAR_BG = "#FFFFFF"
TEXT_DARK = "#2C3E50"
ACCENT = "#B20710"

# Global UI CSS
st.markdown(
    f"""
    <style>
    [data-testid="stAppViewContainer"] {{
        background-color: {BG_LIGHT} !important;
        color: {TEXT_DARK} !important;
    }}
    section.main > div.block-container {{
        background: {CARD_BG};
        border-radius: 12px;
        padding-top: 1rem;
        padding-bottom: 1rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }}
    [data-testid="stHeader"] {{
        background: transparent !important;
    }}
    [data-testid="stSidebar"] {{
        background-color: {SIDEBAR_BG} !important;
        color: {TEXT_DARK} !important;
    }}
    .stExpander {{
        background: {CARD_BG} !important;
        border-radius: 10px;
        box-shadow: 0 1px 6px rgba(0,0,0,0.1);
    }}
    h1, h2, h3, h4, h5, h6 {{ color: {TEXT_DARK} !important; }}
    </style>
    """,
    unsafe_allow_html=True,
)

# Try multiple paths for Netflix data
DATA_PATHS = [
    Path(__file__).parent / "netflix_data_cleaned.csv",
    Path("C:/Shravan pro/netflix_data_cleaned.csv"),
    Path(__file__).parent.parent / "netflix_data_cleaned.csv",
]

@st.cache_data(show_spinner=False)
def load_data():
    df = None
    for path in DATA_PATHS:
        if path.exists():
            df = pd.read_csv(path)
            st.success(f"✅ Data loaded from: {path}")
            break
    
    if df is None:
        st.error("❌ Netflix data file not found. Please ensure 'netflix_data_cleaned.csv' is in the project directory.")
        st.stop()
    
    # Data cleaning
    df.drop_duplicates(subset="show_id", keep="first", inplace=True)
    df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")
    df["month_added"] = df["date_added"].dt.month_name()
    df["year_added"] = df["date_added"].dt.year
    df["day_added"] = df["date_added"].dt.day_name()
    
    return df

def style_plot(fig):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor=CARD_BG,
        plot_bgcolor="#FFFFFF",
        font=dict(color=TEXT_DARK, size=14),
        title_font=dict(size=18, color=TEXT_DARK),
        hoverlabel=dict(font_size=16, bgcolor="#FFFFFF", bordercolor=NETFLIX_RED, font_color=TEXT_DARK),
        xaxis=dict(gridcolor="#E0E0E0"),
        yaxis=dict(gridcolor="#E0E0E0"),
    )
    return fig

def sidebar_filters(df):
    st.sidebar.header("🎛️ Filters")
    filtered = df.copy()
    
    # Type filter
    if "type" in df.columns:
        types = sorted(df["type"].dropna().unique().tolist())
        type_sel = st.sidebar.multiselect("Content Type", options=types, default=types)
        if type_sel:
            filtered = filtered[filtered["type"].isin(type_sel)]
    
    # Rating filter
    if "rating" in df.columns:
        ratings = sorted(df["rating"].dropna().unique().tolist())
        rating_sel = st.sidebar.multiselect("Rating", options=ratings, default=ratings)
        if rating_sel:
            filtered = filtered[filtered["rating"].isin(rating_sel)]
    
    # Year range
    if "year_added" in df.columns:
        min_year = int(df["year_added"].min())
        max_year = int(df["year_added"].max())
        year_range = st.sidebar.slider("Year Added", min_value=min_year, max_value=max_year, value=(min_year, max_year))
        filtered = filtered[(filtered["year_added"] >= year_range[0]) & (filtered["year_added"] <= year_range[1])]
    
    # Country filter
    if "country" in df.columns:
        countries = sorted(df["country"].dropna().unique().tolist())[:50]  # Limit for performance
        country_sel = st.sidebar.multiselect("Country (Top 50)", options=countries, default=[])
        if country_sel:
            filtered = filtered[filtered["country"].isin(country_sel)]
    
    return filtered

def main():
    st.title("🎬 Netflix Content Dashboard")
    st.caption("Comprehensive analysis of Netflix movies and TV shows")
    
    df = load_data()
    filtered = sidebar_filters(df)
    
    # KPIs
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total Titles", f"{len(filtered):,}")
    with c2:
        if "type" in filtered.columns:
            movies = len(filtered[filtered["type"] == "Movie"])
            st.metric("Movies", f"{movies:,}")
    with c3:
        if "type" in filtered.columns:
            tv_shows = len(filtered[filtered["type"] == "TV Show"])
            st.metric("TV Shows", f"{tv_shows:,}")
    with c4:
        if "country" in filtered.columns:
            top_country = filtered["country"].value_counts().index[0] if not filtered.empty else "N/A"
            st.metric("Top Country", top_country)
    
    st.divider()
    
    # Type Distribution Donut
    if "type" in filtered.columns:
        st.subheader("Content Type Distribution")
        type_counts = filtered["type"].value_counts()
        type_pct = (type_counts / len(filtered) * 100).round(1)
        donut_df = pd.DataFrame({
            "type": type_counts.index,
            "count": type_counts.values,
            "percentage": type_pct.values
        })
        fig_donut = px.pie(
            donut_df,
            values="count",
            names="type",
            hole=0.6,
            color="type",
            color_discrete_map={"Movie": NETFLIX_RED, "TV Show": ACCENT},
            title="Movies vs TV Shows"
        )
        fig_donut.update_traces(textposition="inside", textinfo="percent+label", textfont_size=14)
        fig_donut = style_plot(fig_donut)
        st.plotly_chart(fig_donut, use_container_width=True)
    
    # Charts Row 1
    col1, col2 = st.columns(2)
    
    with col1:
        # Rating Distribution
        if "rating" in filtered.columns:
            rating_counts = filtered["rating"].value_counts().head(10)
            fig_rating = px.bar(
                x=rating_counts.values,
                y=rating_counts.index,
                orientation='h',
                title="Top 10 Ratings Distribution",
                color=rating_counts.values,
                color_continuous_scale="Reds"
            )
            fig_rating = style_plot(fig_rating)
            st.plotly_chart(fig_rating, use_container_width=True)
    
    with col2:
        # Releases by Year
        if "year_added" in filtered.columns and "type" in filtered.columns:
            yearly = filtered.groupby(["year_added", "type"]).size().reset_index(name="count")
            fig_year = px.line(
                yearly,
                x="year_added",
                y="count",
                color="type",
                markers=True,
                title="Content Added Over Time",
                color_discrete_map={"Movie": NETFLIX_RED, "TV Show": ACCENT}
            )
            fig_year = style_plot(fig_year)
            st.plotly_chart(fig_year, use_container_width=True)
    
    # Top Countries
    if "country" in filtered.columns and "type" in filtered.columns:
        st.subheader("Top Countries by Content")
        country_data = filtered.groupby(["country", "type"]).size().reset_index(name="count")
        top_countries = country_data.nlargest(20, "count")
        fig_country = px.bar(
            top_countries,
            x="country",
            y="count",
            color="type",
            title="Top 20 Countries",
            color_discrete_map={"Movie": NETFLIX_RED, "TV Show": ACCENT}
        )
        fig_country.update_xaxes(tickangle=45)
        fig_country = style_plot(fig_country)
        st.plotly_chart(fig_country, use_container_width=True)
    
    # Top Genres
    if "listed_in" in filtered.columns and "type" in filtered.columns:
        st.subheader("Top Genres")
        genre_data = filtered.groupby(["listed_in", "type"]).size().reset_index(name="count")
        top_genres = genre_data.nlargest(20, "count")
        fig_genre = px.bar(
            top_genres,
            x="listed_in",
            y="count",
            color="type",
            title="Top 20 Genres",
            color_discrete_map={"Movie": NETFLIX_RED, "TV Show": ACCENT}
        )
        fig_genre.update_xaxes(tickangle=45)
        fig_genre = style_plot(fig_genre)
        st.plotly_chart(fig_genre, use_container_width=True)
    
    # Monthly Releases
    if "month_added" in filtered.columns and "type" in filtered.columns:
        st.subheader("Releases by Month")
        monthly = filtered.groupby(["month_added", "type"]).size().reset_index(name="count")
        month_order = ["January", "February", "March", "April", "May", "June", 
                      "July", "August", "September", "October", "November", "December"]
        monthly["month_added"] = pd.Categorical(monthly["month_added"], categories=month_order, ordered=True)
        monthly = monthly.sort_values("month_added")
        fig_month = px.bar(
            monthly,
            x="month_added",
            y="count",
            color="type",
            title="Content Added by Month",
            color_discrete_map={"Movie": NETFLIX_RED, "TV Show": ACCENT}
        )
        fig_month.update_xaxes(tickangle=45)
        fig_month = style_plot(fig_month)
        st.plotly_chart(fig_month, use_container_width=True)
    
    # Data Table
    with st.expander("📊 View Filtered Data", expanded=False):
        display_cols = ["title", "type", "director", "country", "listed_in", "rating", "duration", "year_added"]
        available_cols = [col for col in display_cols if col in filtered.columns]
        st.dataframe(filtered[available_cols], use_container_width=True, hide_index=True)
        csv_bytes = filtered.to_csv(index=False).encode("utf-8")
        st.download_button("Download Filtered Data (CSV)", data=csv_bytes, file_name="netflix_filtered.csv", mime="text/csv")

if __name__ == "__main__":
    main()

