import sys
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px

# Add project root to Python's import path.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.database.connection import engine

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Nigeria FX Intelligence",
    page_icon="🇳🇬",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM DESIGN
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #EAF4FF 0%, #F3F8FF 55%, #E6F0FF 100%);
    color: #172B4D;
}
[data-testid="stHeader"] {
    background-color: #EAF4FF;
}
h1, h2, h3 {
    color: #F8FAFC;
}
[data-testid="stMetric"] {
    background: #162438;
    border: 1px solid #263B52;
    padding: 18px;
    border-radius: 12px;
}
[data-testid="stMetricLabel"] {
    color: #A7B7C9;
}
[data-testid="stMetricValue"] {
    color: #34D399;
}
.stTabs [data-baseweb="tab"] {
    color: #D1D5DB;
}
div[data-testid="stDataFrame"] {
    border: 1px solid #263B52;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# DATA
# --------------------------------------------------

@st.cache_data(ttl=60)
def load_data():
    query = """
        SELECT
            id, source, market_type,
            base_currency, quote_currency,
            rate_type, rate, observation_date
        FROM fx_rates
        ORDER BY observation_date ASC
    """
    with engine.connect() as connection:
        return pd.read_sql(query, connection)


try:
    df = load_data()

    if df.empty:
        st.warning("No exchange-rate records found.")
        st.stop()

    df["observation_date"] = pd.to_datetime(
        df["observation_date"]
    )
    df["rate_type"] = df["rate_type"].str.lower()

    # --------------------------------------------------
    # LATEST MARKET VALUES
    # --------------------------------------------------

    official = df[
        (df["market_type"] == "official") &
        (df["rate_type"] == "closing")
    ].sort_values("observation_date")

    parallel = df[
        (df["market_type"] == "parallel") &
        (df["rate_type"].isin(["buy", "sell"]))
    ]

    latest_official = official.iloc[-1] if not official.empty else None

    parallel_pivot = parallel.pivot_table(
        index="observation_date",
        columns="rate_type",
        values="rate",
        aggfunc="last"
    ).dropna(subset=["buy", "sell"])

    latest_parallel = (
        parallel_pivot.iloc[-1]
        if not parallel_pivot.empty else None
    )

    parallel_date = (
        parallel_pivot.index[-1]
        if not parallel_pivot.empty else None
    )

    # --------------------------------------------------
    # HEADER
    # --------------------------------------------------

    st.title("🇳🇬 Nigeria FX Intelligence")
    st.caption(
        "Official and Parallel Market Exchange Rate Analytics"
    )

    st.markdown(
        "**Market intelligence | Historical trends | Data analytics**"
    )

    st.divider()

    # --------------------------------------------------
    # SIDEBAR
    # --------------------------------------------------

    st.sidebar.title("Dashboard Controls")

    markets = st.sidebar.multiselect(
        "Select market",
        options=sorted(df["market_type"].dropna().unique()),
        default=sorted(df["market_type"].dropna().unique())
    )

    min_date = df["observation_date"].min().date()
    max_date = df["observation_date"].max().date()

    date_range = st.sidebar.date_input(
        "Observation period",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    st.sidebar.caption("Data refreshes every 60 seconds.")

    # --------------------------------------------------
    # KPI CARDS
    # --------------------------------------------------

    st.subheader("Market Overview")

    c1, c2, c3, c4 = st.columns(4)

    if latest_official is not None:
        official_rate = float(latest_official["rate"])
        c1.metric(
            "CBN Closing Rate",
            f"₦{official_rate:,.2f}",
            help=f"Observation date: {latest_official['observation_date'].strftime("%d %B %Y")}"
        )
    else:
        official_rate = None
        c1.metric("CBN Closing Rate", "N/A")

    if latest_parallel is not None:
        buy_rate = float(latest_parallel["buy"])
        sell_rate = float(latest_parallel["sell"])
        midpoint = (buy_rate + sell_rate) / 2

        c2.metric("Parallel Buy", f"₦{buy_rate:,.2f}")
        c3.metric("Parallel Sell", f"₦{sell_rate:,.2f}")
    else:
        buy_rate = sell_rate = midpoint = None
        c2.metric("Parallel Buy", "N/A")
        c3.metric("Parallel Sell", "N/A")

    if official_rate is not None and midpoint is not None:
        premium = ((midpoint - official_rate) / official_rate) * 100
        c4.metric("Indicative Premium", f"{premium:.2f}%")
    else:
        c4.metric("Indicative Premium", "N/A")

    if latest_official is not None and parallel_date is not None:
        st.caption(
            f"CBN observation: {latest_official['observation_date'].strftime("%d %B %Y")} "
            f"| Parallel observation: {parallel_date.strftime("%d %B %Y")}. "
            "The premium compares the latest available observations, "
            "which may be from different dates."
        )

    st.divider()

    # --------------------------------------------------
    # TABS
    # --------------------------------------------------

    overview, trends, analysis, explorer, quality = st.tabs([
        "Overview",
        "Market Trends",
        "Rate Analysis",
        "Data Explorer",
        "Data Quality"
    ])

    # Apply filters
    filtered = df[df["market_type"].isin(markets)].copy()

    if len(date_range) == 2:
        start_date, end_date = date_range
        filtered = filtered[
            filtered["observation_date"].dt.date.between(
                start_date, end_date
            )
        ]

    # --------------------------------------------------
    # OVERVIEW
    # --------------------------------------------------

    with overview:
        st.subheader("Latest Market Position")

        left, right = st.columns(2)

        with left:
            st.markdown("#### Official Market")
            if latest_official is not None:
                st.metric(
                    "Latest CBN Closing",
                    f"₦{official_rate:,.2f}"
                )
                st.caption(
                    f"Date: {latest_official['observation_date'].strftime("%d %B %Y")}"
                )


        with right:
            st.markdown("#### Parallel Market")
            if latest_parallel is not None:
                st.metric(
                    "Latest Midpoint",
                    f"₦{midpoint:,.2f}"
                )
                st.caption(
                    f"Date: {parallel_date.strftime("%d %B %Y")}"
                )

        st.info(
            "The parallel midpoint is calculated from the buying "
            "and selling rates recorded on the same observation date."
        )

   
    # --------------------------------------------------
    # MARKET TRENDS
    # --------------------------------------------------

    with trends:
        st.subheader("USD/NGN Historical Trends")

        official_chart = filtered[
            (filtered["market_type"] == "official") &
            (filtered["rate_type"] == "closing")
        ][["observation_date", "rate"]].copy()

        official_chart["Series"] = "CBN Official Closing Rate"

        parallel_chart = filtered[
            (filtered["market_type"] == "parallel") &
            (filtered["rate_type"].isin(["buy", "sell"]))
        ].pivot_table(
            index="observation_date",
            columns="rate_type",
            values="rate",
            aggfunc="last"
        ).dropna(subset=["buy", "sell"])

        if not parallel_chart.empty:
            parallel_chart = parallel_chart.reset_index()

            parallel_chart["rate"] = (
                parallel_chart["buy"] + parallel_chart["sell"]
            ) / 2

            parallel_chart["Series"] = "Parallel Market Midpoint"

            parallel_chart = parallel_chart[
                ["observation_date", "rate", "Series"]
            ]
        else:
            parallel_chart = pd.DataFrame(
                columns=["observation_date", "rate", "Series"]
            )

        chart_data = pd.concat(
            [official_chart, parallel_chart],
            ignore_index=True
        )

        if not chart_data.empty:
            fig = px.line(
                chart_data,
                x="observation_date",
                y="rate",
                color="Series",
                markers=True,
                title="Official Closing Rate vs Parallel Market Midpoint",
                color_discrete_map={
                    "CBN Official Closing Rate": "#047857",
                    "Parallel Market Midpoint": "#D69E2E"
                }
            )

            fig.update_layout(
                template="plotly_white",
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                font_color="#17365D",
                font_size=14,
                title_font_color="#123B63",
                xaxis_title="Observation Date",
                yaxis_title="Exchange Rate (₦)",
                xaxis_tickfont_color="#24476B",
                yaxis_tickfont_color="#24476B",
                legend_title_text="Market",
                legend_font_color="#17365D"
            )

            fig.update_traces(line_width=3, marker_size=8)

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("No matching trend records found.")

        st.caption(
            "Only dates with both parallel buy and sell rates "
            "are used to calculate the parallel midpoint. "
            "The two market series may have different observation dates."
        )

    # --------------------------------------------------
    # RATE ANALYSIS
    # --------------------------------------------------

    with analysis:
        st.subheader("CBN Rate Components")

        cbn = filtered[
            filtered["market_type"] == "official"
        ]

        rate_types = [
            "closing",
            "highest",
            "lowest",
            "simple_average",
            "weighted_average"
        ]

        cbn_summary = cbn[
            cbn["rate_type"].isin(rate_types)
        ].copy()

        if not cbn_summary.empty:
            fig = px.line(
                cbn_summary,
                x="observation_date",
                y="rate",
                color="rate_type",
                title="CBN Official Rate Components",
                markers=True
            )

            fig.update_layout(
                template="plotly_white",
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                font_family="Arial",
                font_color="#17365D",
                font_size=14,
                title_font_color="#123B63",
                title_font_size=20,
                xaxis_title="Observation Date",
                xaxis_title_font_color="#17365D",
                xaxis_tickfont_color="#24476B",
                xaxis_showgrid=True,
                xaxis_gridcolor="#DCE8F5",
                xaxis_zeroline=False,
                yaxis_title="Exchange Rate (₦)",
                yaxis_title_font_color="#17365D",
                yaxis_tickfont_color="#24476B",
                yaxis_showgrid=True,
                yaxis_gridcolor="#DCE8F5",
                yaxis_zeroline=False,
                legend_title_text="Rate Type",
                legend_font_color="#17365D",
                legend_bgcolor="#EAF4FF",
                hoverlabel_bgcolor="#123B63",
                hoverlabel_font_color="#FFFFFF",
                margin_l=20,
                margin_r=20,
                margin_t=70,
                margin_b=20
            )

            fig.update_traces(
                line_width=2.5,
                marker_size=6
            )

            st.plotly_chart(fig, use_container_width=True)

            display_cbn = cbn_summary.copy()
            display_cbn["observation_date"] = (
                display_cbn["observation_date"].dt.strftime("%d %B %Y")
            )

            st.dataframe(
                display_cbn.sort_values(
                    "observation_date",
                    ascending=False
                ),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No CBN rate components in this selection.")

    # --------------------------------------------------
    # DATA EXPLORER
    # --------------------------------------------------

    with explorer:
        st.subheader("Exchange Rate Records")

        search = st.text_input(
            "Search source or rate type"
        )

        table_data = filtered.copy()

        if search:
            table_data = table_data[
                table_data["source"].str.contains(
                    search, case=False, na=False
                ) |
                table_data["rate_type"].str.contains(
                    search, case=False, na=False
                )
            ]

        display_data = table_data.copy()

        display_data["observation_date"] = (
            display_data["observation_date"].dt.strftime("%d %b %Y")
        )

        st.dataframe(
            display_data.sort_values(
                "observation_date",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )
        

        csv = table_data.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download filtered data (CSV)",
            data=csv,
            file_name="nigeria_fx_rates.csv",
            mime="text/csv"
        )

        st.caption(f"{len(table_data):,} records displayed.")

    # --------------------------------------------------
    # DATA QUALITY
    # --------------------------------------------------

    with quality:
        st.subheader("Data Quality & Freshness")

        q1, q2, q3 = st.columns(3)

        q1.metric("Total Records", f"{len(df):,}")
        q2.metric(
            "Data Sources",
            str(df["source"].nunique())
        )
        q3.metric(
            "Market Categories",
            str(df["market_type"].nunique())
        )

        freshness = (
            df.groupby(["source", "market_type"])
            .agg(
                records=("id", "count"),
                latest_observation=("observation_date", "max")
            )
            .reset_index()
        )

        st.markdown("#### Source Freshness")
        st.dataframe(
            freshness,
            use_container_width=True,
            hide_index=True
        )

        st.markdown("#### Rate Type Coverage")

        coverage = (
            df.groupby(["market_type", "rate_type"])
            .size()
            .reset_index(name="records")
        )

        st.dataframe(
            coverage,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Freshness refers to the latest observation date in the database, "
            "not necessarily the time the pipeline last executed."
        )

except Exception as e:
    st.error(f"Dashboard error: {e}")
