import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import pydeck as pdk
from pathlib import Path

st.set_page_config(page_title="Accident Insights Dashboard", layout="wide", page_icon="🚦")

# Requested palette (dark default with light-black background)
PRIMARY = "#1976D2"  # Accent / neutral elements (Blue)
SECONDARY = "#1976D2"
ACCENT = "#1976D2"
BG_LIGHT = "#1E1E1E"  # Light black (dark gray) app background
CARD_BG = "#262626"   # Dark card background
SIDEBAR_BG = "#1E1E1E"  # Sidebar matches background
TEXT_DARK = "#E5E7EB"  # Light text on dark bg

# Severity colors (hex + RGB for map)
SEVERITY_HEX = {
    "Fatal": "#C41E3A",     # Dark Red
    "Serious": "#FF8C00",   # Dark Orange
    "Slight": "#4CAF50",    # Medium Green
}
SEVERITY_COLOR_RGB = {
    "Fatal": (196, 30, 58),
    "Serious": (255, 140, 0),
    "Slight": (76, 175, 80),
}

COLOR_SEQUENCE = [SEVERITY_HEX["Slight"], SEVERITY_HEX["Serious"], SEVERITY_HEX["Fatal"], PRIMARY]

# Global UI CSS
st.markdown(
    f"""
    <style>
    /* App background and text */
    [data-testid="stAppViewContainer"] {{
        background-color: {BG_LIGHT} !important;
        color: {TEXT_DARK} !important;
    }}
    /* Main content container cards */
    section.main > div.block-container {{
        background: {CARD_BG};
        border-radius: 12px;
        padding-top: 1rem;
        padding-bottom: 1rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.35);
    }}
    /* Header strip transparent */
    [data-testid="stHeader"] {{
        background: transparent !important;
    }}
    /* Sidebar background */
    [data-testid="stSidebar"] {{
        background-color: {SIDEBAR_BG} !important;
        color: {TEXT_DARK} !important;
        box-shadow: 2px 0 8px rgba(0,0,0,0.35);
    }}
    /* Inputs and expanders */
    .stExpander, .st-emotion-cache-ue6h4q {{
        background: {CARD_BG} !important;
        border-radius: 10px;
        box-shadow: 0 1px 6px rgba(0,0,0,0.3);
    }}
    h1, h2, h3, h4, h5, h6 {{ color: {TEXT_DARK} !important; }}
    </style>
    """,
    unsafe_allow_html=True,
)

DATA_PATH = Path(__file__).parent / "Accident_Data_Cleaned.csv"

@st.cache_data(show_spinner=False)
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    # Parse date
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    # Clean and standardize some columns
    categorical_cols = [
        "accident_severity",
        "day_of_week",
        "road_type",
        "light_conditions",
        "weather_conditions",
        "road_surface_conditions",
        "urban_or_rural_area",
        "did_police_officer_attend_scene_of_accident",
    ]
    for col in categorical_cols:
        if col in df.columns:
            df[col] = df[col].astype(str)
    # Derive helper columns
    if "date" in df.columns:
        df["year"] = df["date"].dt.year
        df["month"] = df["date"].dt.to_period("M").dt.to_timestamp()
    return df


def kpi_card(label: str, value: str):
    st.metric(label, value)


def style_plot(fig, *, dark: bool = False):
    # force dark styling to match light-black background
    template = "plotly_dark"
    paper_bg = BG_LIGHT
    plot_bg = CARD_BG
    font_color = TEXT_DARK
    grid = "#374151"
    fig.update_layout(
        template=template,
        paper_bgcolor=paper_bg,
        plot_bgcolor=plot_bg,
        font=dict(family="Segoe UI, Inter, system-ui, sans-serif", size=14, color=font_color),
        title_font=dict(size=18, color=font_color, family="Segoe UI, Inter, system-ui, sans-serif"),
        hoverlabel=dict(font_size=16, bgcolor="#111827", bordercolor="#94a3b8", font_color="#e5e7eb"),
        margin=dict(l=40, r=20, t=40, b=40),
        xaxis=dict(gridcolor=grid),
        yaxis=dict(gridcolor=grid),
    )
    # Apply per-trace styling compatible with the trace type
    for tr in fig.data:
        t = getattr(tr, "type", None)
        if t in ("scatter", "scattergl"):
            tr.update(line=dict(width=3))
            tr.update(marker=dict(size=max(9, getattr(getattr(tr, "marker", {}), "size", 0) or 0)))
        elif t in ("bar", "histogram"):
            tr.update(marker=dict(line=dict(width=1)))
        else:
            if hasattr(tr, "marker"):
                tr.update(marker=dict(size=9))
    return fig


def build_insights(df: pd.DataFrame) -> str:
    insights = []
    if df.empty:
        return "No data for current filters."
    # Severity distribution
    if "accident_severity" in df.columns and not df["accident_severity"].empty:
        sev_counts = df["accident_severity"].value_counts(normalize=False)
        sev_share = df["accident_severity"].value_counts(normalize=True).mul(100).round(1)
        top_sev = sev_counts.idxmax()
        insights.append(f"Most accidents are {top_sev} ({sev_share[top_sev]}%).")
    # Day of week
    if "day_of_week" in df.columns and df["day_of_week"].notna().any():
        dow = df["day_of_week"].value_counts()
        top_dow = dow.idxmax()
        insights.append(f"Peak day is {top_dow} with {dow[top_dow]} accidents.")
    # Weather impact (rough: serious share by weather)
    if set(["accident_severity", "weather_conditions"]).issubset(df.columns):
        if df["accident_severity"].notna().any():
            wx_rate = (
                df.groupby("weather_conditions")["accident_severity"]
                .apply(lambda s: (s.str.lower() == "serious").mean())
                .sort_values(ascending=False)
            )
            if len(wx_rate) > 0:
                worst_wx = wx_rate.index[0]
                insights.append(
                    f"Highest serious-accident share observed under '{worst_wx}'."
                )
    # Surface conditions
    if set(["accident_severity", "road_surface_conditions"]).issubset(df.columns):
        serious_by_surface = (
            df.groupby("road_surface_conditions")["accident_severity"]
            .apply(lambda s: (s.str.lower() == "serious").mean())
            .sort_values(ascending=False)
        )
        if not serious_by_surface.empty:
            insights.append(
                f"Surface with highest serious share: {serious_by_surface.index[0]}."
            )
    return " \n".join(insights)

# Helper: severity color map for Plotly
SEVERITY_COLOR_MAP = {k: v for k, v in SEVERITY_HEX.items()}


def sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.header("Filters")
    # Theme toggle is omitted; dark theme forced to match background

    filtered = df.copy()
    # Date range
    if "date" in df.columns:
        min_date = pd.to_datetime(df["date"]).min()
        max_date = pd.to_datetime(df["date"]).max()
        start, end = st.sidebar.date_input(
            "Date range",
            value=(min_date.date(), max_date.date()),
            min_value=min_date.date(),
            max_value=max_date.date(),
        )
        if start and end:
            mask = (filtered["date"] >= pd.to_datetime(start)) & (filtered["date"] <= pd.to_datetime(end))
            filtered = filtered.loc[mask]
    # Severity
    if "accident_severity" in df.columns:
        sev_options = sorted(filtered["accident_severity"].dropna().unique().tolist())
        sev_sel = st.sidebar.multiselect("Severity", options=sev_options, default=sev_options)
        if sev_sel:
            filtered = filtered[filtered["accident_severity"].isin(sev_sel)]
    # Day of week
    if "day_of_week" in df.columns:
        dow_options = sorted(filtered["day_of_week"].dropna().unique().tolist())
        dow_sel = st.sidebar.multiselect("Day of week", options=dow_options, default=dow_options)
        if dow_sel:
            filtered = filtered[filtered["day_of_week"].isin(dow_sel)]
    # Weather
    if "weather_conditions" in df.columns:
        wx_options = sorted(filtered["weather_conditions"].dropna().unique().tolist())
        wx_sel = st.sidebar.multiselect("Weather", options=wx_options, default=wx_options)
        if wx_sel:
            filtered = filtered[filtered["weather_conditions"].isin(wx_sel)]
    # Surface
    if "road_surface_conditions" in df.columns:
        surf_options = sorted(filtered["road_surface_conditions"].dropna().unique().tolist())
        surf_sel = st.sidebar.multiselect("Road surface", options=surf_options, default=surf_options)
        if surf_sel:
            filtered = filtered[filtered["road_surface_conditions"].isin(surf_sel)]
    # Speed limit
    if "speed_limit" in df.columns:
        sl_min = int(pd.to_numeric(filtered["speed_limit"], errors="coerce").min())
        sl_max = int(pd.to_numeric(filtered["speed_limit"], errors="coerce").max())
        sl_sel = st.sidebar.slider("Speed limit", min_value=sl_min, max_value=sl_max, value=(sl_min, sl_max), step=5)
        filtered = filtered[(pd.to_numeric(filtered["speed_limit"], errors="coerce") >= sl_sel[0]) & (pd.to_numeric(filtered["speed_limit"], errors="coerce") <= sl_sel[1])]
    return filtered


def main():
    st.title("🚦 Accident Insights Dashboard")
    st.caption("Interactive analysis of accidents by severity, conditions, and location")

    if not DATA_PATH.exists():
        st.error(f"Data file not found at {DATA_PATH}")
        st.stop()

    df = load_data(DATA_PATH)
    filtered = sidebar_filters(df)

    # Reported Key Stats (fixed panel)
    with st.expander("Reported Key Stats (provided)", expanded=False):
        st.markdown(
            """
**1. Severity Distribution**
- Slight: 51,975 (87%)
- Serious: 7,377 (12%)
- Fatal: 646 (1%)
> Most accidents are slight, but the fatal share (1%) is critical for policy focus.

**2. Accidents by Day of the Week**
- Friday (highest): 9,792
- Sunday (lowest): 6,544
> Accidents peak on Fridays, possibly due to end-of-week rush/social travel.

**3. Urban vs Rural**
- Urban: 48,901 (82%)
- Rural: 11,073 (18%)
> Majority in urban areas, but rural accidents tend to be more severe.

**4. Weather Conditions (Top 5)**
- Fine, no high winds → 49,807 (83%)
- Raining, no high winds → 7,075 (12%)
- Other (fog, snow, etc.) → <5%
> Weather isn’t the main driver — human/road factors may matter more.

**5. Light Conditions**
- Daylight → 43,180 (72%)
- Darkness (lights lit) → 14,969 (25%)
- Darkness (no lights/unlit) → 1,849 (3%)
> Night accidents are less frequent but deadlier.

**6. Police Attendance**
- Yes → 48,138 (80%)
- No → 11,158 (19%)
- Unknown → 702
> About 1 in 5 accidents have no police presence, which may affect outcomes.

**7. Severity-wise averages**
- Fatal → ~1.86 casualties, 1.39 vehicles
- Serious → ~1.42 casualties, 1.30 vehicles
- Slight → ~1.30 casualties, 1.28 vehicles
> Fatal cases often involve more casualties per crash even with fewer vehicles.
            """
        )

    # KPIs
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Accidents", f"{len(filtered):,}")
    with c2:
        kpi_card("Vehicles involved", f"{int(pd.to_numeric(filtered['number_of_vehicles'], errors='coerce').sum()):,}")
    with c3:
        kpi_card("Casualties", f"{int(pd.to_numeric(filtered['number_of_casualties'], errors='coerce').sum()):,}")
    with c4:
        if "accident_severity" in filtered.columns and not filtered.empty:
            sev_share = filtered["accident_severity"].value_counts(normalize=True).mul(100).round(1)
            common = sev_share.idxmax()
            kpi_card("Most common severity", f"{common} ({sev_share[common]}%)")

    st.divider()

    # Severity Donut Chart (standout feature)
    if "accident_severity" in filtered.columns and not filtered.empty:
        st.subheader("Severity distribution")
        sev_counts = filtered["accident_severity"].value_counts()
        sev_pct = (sev_counts / len(filtered) * 100).round(1)
        donut_df = pd.DataFrame({
            "severity": sev_counts.index,
            "count": sev_counts.values,
            "percentage": sev_pct.values
        })
        fig_donut = px.pie(
            donut_df,
            values="count",
            names="severity",
            hole=0.5,
            color="severity",
            color_discrete_map=SEVERITY_COLOR_MAP,
            title="Severity Distribution (Donut Chart)",
            labels={"count": "Count", "severity": "Severity"}
        )
        fig_donut.update_traces(textposition="inside", textinfo="percent+label", textfont_size=14)
        fig_donut.update_layout(
            template="plotly_dark",
            paper_bgcolor=CARD_BG,
            plot_bgcolor=CARD_BG,
            font=dict(color=TEXT_DARK, size=14),
            title_font=dict(size=18, color=TEXT_DARK),
            showlegend=True,
            legend=dict(font=dict(color=TEXT_DARK))
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    # Trends
    left, right = st.columns((2,1))
    with left:
        if "month" in filtered.columns and "accident_severity" in filtered.columns:
            # Stacked area chart by severity
            monthly_sev = filtered.groupby(["month", "accident_severity"]).size().reset_index(name="count")
            monthly_sev = monthly_sev.pivot(index="month", columns="accident_severity", values="count").fillna(0)
            fig_area = px.area(
                monthly_sev,
                title="Accidents over time by severity (Stacked)",
                color_discrete_map=SEVERITY_COLOR_MAP,
                labels={"value": "Accidents", "month": "Month"}
            )
            fig_area = style_plot(fig_area, dark=True)
            st.plotly_chart(fig_area, use_container_width=True)
        elif "month" in filtered.columns:
            by_month = filtered.groupby("month").size().reset_index(name="accidents")
            fig = px.line(by_month, x="month", y="accidents", markers=True, title="Accidents over time", color_discrete_sequence=[PRIMARY])
            fig = style_plot(fig, dark=True)
            st.plotly_chart(fig, use_container_width=True)
    with right:
        if "accident_severity" in filtered.columns:
            by_sev = filtered["accident_severity"].value_counts().reset_index()
            by_sev.columns = ["accident_severity", "count"]
            by_sev["percentage"] = (by_sev["count"] / by_sev["count"].sum() * 100).round(1)
            fig = px.bar(by_sev, x="accident_severity", y="count", title="By severity", color="accident_severity", color_discrete_map=SEVERITY_COLOR_MAP, text="percentage")
            fig.update_traces(texttemplate="%{text}%", textposition="outside")
            fig = style_plot(fig, dark=True)
            st.plotly_chart(fig, use_container_width=True)

    # Breakdown charts
    c5, c6 = st.columns(2)
    with c5:
        if "day_of_week" in filtered.columns:
            by_dow = filtered["day_of_week"].value_counts().reset_index()
            by_dow.columns = ["day_of_week", "count"]
            fig = px.bar(by_dow, x="day_of_week", y="count", title="By day of week", color_discrete_sequence=[PRIMARY])
            fig = style_plot(fig, dark=True)
            st.plotly_chart(fig, use_container_width=True)
    with c6:
        if "road_type" in filtered.columns:
            by_rt = filtered["road_type"].value_counts().reset_index()
            by_rt.columns = ["road_type", "count"]
            fig = px.bar(by_rt, x="road_type", y="count", title="By road type", color_discrete_sequence=[PRIMARY])
            fig = style_plot(fig, dark=True)
            st.plotly_chart(fig, use_container_width=True)

    # Map + Table (2D)
    if set(["latitude", "longitude"]).issubset(filtered.columns) and not filtered.empty:
        st.subheader("Map of accidents")
        map_df = filtered[["latitude", "longitude", "accident_severity", "weather_conditions", "date", "speed_limit", "road_type", "day_of_week"]].dropna()
        map_df = map_df.rename(columns={"latitude": "lat", "longitude": "lon"})
        # Map layer with severity colors
        get_color_js = "[severity == 'Fatal' ? 196 : (severity == 'Serious' ? 255 : 76), severity == 'Fatal' ? 30 : (severity == 'Serious' ? 140 : 175), severity == 'Fatal' ? 58 : (severity == 'Serious' ? 0 : 80), 175]"
        layer = pdk.Layer(
            "ScatterplotLayer",
            data=map_df.assign(severity=map_df["accident_severity"].astype(str)),
            get_position="[lon, lat]",
            get_radius=60,
            get_fill_color=get_color_js,
            pickable=True,
            stroked=True,
            get_line_color="[255,255,255]",
            line_width_min_pixels=1,
        )
        view_state = pdk.ViewState(latitude=float(map_df["lat"].mean()), longitude=float(map_df["lon"].mean()), zoom=5)
        deck = pdk.Deck(
            layers=[layer],
            initial_view_state=view_state,
            tooltip={"text": "{accident_severity} | {weather_conditions}"},
            map_style="dark",
        )
        st.pydeck_chart(deck)

        st.markdown("**Plotted points (table)**")
        st.dataframe(map_df.reset_index(drop=True), use_container_width=True, hide_index=True)
        csv_bytes = map_df.to_csv(index=False).encode("utf-8")
        st.download_button("Download map data (CSV)", data=csv_bytes, file_name="map_points.csv", mime="text/csv")

    # 3D Severity Map
    if set(["latitude", "longitude"]).issubset(filtered.columns) and not filtered.empty:
        st.subheader("3D severity map")
        map3d_df = filtered[["latitude", "longitude", "accident_severity"]].dropna().rename(columns={"latitude": "lat", "longitude": "lon"})
        # Compute severity share for clear hover percentage
        total_acc = len(map3d_df)
        sev_counts = map3d_df["accident_severity"].value_counts()
        share_map = (sev_counts / total_acc * 100).round(2).to_dict()
        map3d_df["severity_share"] = map3d_df["accident_severity"].map(share_map)
        # Elevation by severity weight
        weight = {"Slight": 20, "Serious": 60, "Fatal": 120}
        map3d_df["elevation"] = map3d_df["accident_severity"].map(weight)
        column_layer = pdk.Layer(
            "ColumnLayer",
            data=map3d_df.assign(severity=map3d_df["accident_severity"].astype(str)),
            get_position="[lon, lat]",
            get_elevation="elevation",
            elevation_scale=30,
            radius=100,
            extruded=True,
            pickable=True,
            get_fill_color="[severity == 'Fatal' ? 196 : (severity == 'Serious' ? 255 : 76), severity == 'Fatal' ? 30 : (severity == 'Serious' ? 140 : 175), severity == 'Fatal' ? 58 : (severity == 'Serious' ? 0 : 80), 200]",
        )
        vstate = pdk.ViewState(latitude=float(map3d_df["lat"].mean()), longitude=float(map3d_df["lon"].mean()), zoom=5, pitch=50, bearing=10)
        deck3d = pdk.Deck(
            layers=[column_layer],
            initial_view_state=vstate,
            map_style="dark",
            tooltip={"html": "<b>{accident_severity}</b> — {severity_share}%", "style": {"color": "white"}},
        )
        st.pydeck_chart(deck3d)

    # Insights
    st.subheader("Insights and explanations")
    st.write(build_insights(filtered))


if __name__ == "__main__":
    main()
