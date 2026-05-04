from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="U.S. Labor Market Dashboard",
    page_icon="📊",
    layout="wide",
)

DATA_PATH = Path("data/bls_labor_data.csv")

st.title("U.S. Labor Market Dashboard with Healthcare Focus")
st.write(
    "This dashboard tracks major U.S. labor market indicators and connects them "
    "to healthcare workforce trends."
)


@st.cache_data
def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        return pd.DataFrame()
    df = pd.read_csv(DATA_PATH)
    if df.empty:
        return df
    df["date"] = pd.to_datetime(df["date"])
    return df


df = load_data()

if df.empty:
    st.warning(
        "No BLS data found yet. Run `python scripts/collect_bls_data.py` first, "
        "then refresh this dashboard."
    )
    st.stop()

min_date = df["date"].min().date()
max_date = df["date"].max().date()

st.sidebar.header("Dashboard Filters")
selected_range = st.sidebar.date_input(
    "Choose date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

if isinstance(selected_range, tuple) and len(selected_range) == 2:
    start_date, end_date = selected_range
else:
    start_date, end_date = min_date, max_date

filtered = df[(df["date"].dt.date >= start_date) & (df["date"].dt.date <= end_date)]

latest_date = filtered["date"].max()
latest = filtered[filtered["date"] == latest_date]

st.subheader("Latest Labor Market Snapshot")
cols = st.columns(4)
metric_names = [
    "Unemployment Rate",
    "Labor Force Participation Rate",
    "Average Hourly Earnings - Total Private",
    "Healthcare Employment",
]

for col, name in zip(cols, metric_names):
    row = latest[latest["series_name"] == name]
    if not row.empty:
        value = row.iloc[0]["value"]
        change = row.iloc[0]["month_to_month_change"]
        label = name.replace(" - Total Private", "")
        col.metric(label, f"{value:,.2f}", None if pd.isna(change) else f"{change:,.2f}")

st.caption(f"Latest month in dataset: {latest_date.strftime('%B %Y')}")

st.divider()

left, right = st.columns(2)

with left:
    st.subheader("Unemployment Rate Over Time")
    chart_df = filtered[filtered["series_name"] == "Unemployment Rate"]
    fig = px.line(chart_df, x="date", y="value", markers=True, labels={"value": "Percent", "date": "Date"})
    st.plotly_chart(fig, use_container_width=True)
    st.write("This chart shows whether unemployment is rising, falling, or staying stable over time.")

with right:
    st.subheader("Labor Force Participation Rate")
    chart_df = filtered[filtered["series_name"] == "Labor Force Participation Rate"]
    fig = px.line(chart_df, x="date", y="value", markers=True, labels={"value": "Percent", "date": "Date"})
    st.plotly_chart(fig, use_container_width=True)
    st.write("This helps explain how many people are active in the labor market.")

left, right = st.columns(2)

with left:
    st.subheader("Average Hourly Earnings")
    chart_df = filtered[filtered["series_name"] == "Average Hourly Earnings - Total Private"]
    fig = px.line(chart_df, x="date", y="value", markers=True, labels={"value": "Dollars", "date": "Date"})
    st.plotly_chart(fig, use_container_width=True)
    st.write("Wage trends matter for staffing, hiring, and operating costs.")

with right:
    st.subheader("Healthcare Employment")
    chart_df = filtered[filtered["series_name"] == "Healthcare Employment"]
    fig = px.line(chart_df, x="date", y="value", markers=True, labels={"value": "Employment", "date": "Date"})
    st.plotly_chart(fig, use_container_width=True)
    st.write("This connects the dashboard directly to healthcare workforce demand.")

st.subheader("Compare Selected Labor Indicators")
selected_series = st.multiselect(
    "Choose indicators to compare",
    options=sorted(filtered["series_name"].unique()),
    default=["Total Nonfarm Employment", "Healthcare Employment"],
)

compare_df = filtered[filtered["series_name"].isin(selected_series)].copy()

if not compare_df.empty:
    # Index each series to 100 at its first visible observation so indicators with different units can be compared.
    compare_df["indexed_value"] = compare_df.groupby("series_name")["value"].transform(lambda x: x / x.iloc[0] * 100)
    fig = px.line(
        compare_df,
        x="date",
        y="indexed_value",
        color="series_name",
        markers=True,
        labels={"indexed_value": "Index, first selected month = 100", "date": "Date", "series_name": "Indicator"},
    )
    st.plotly_chart(fig, use_container_width=True)
    st.write(
        "Indexing makes it easier to compare trends across indicators that use different units, "
        "such as employment counts, percentages, and dollars."
    )

st.subheader("Data Table")
st.dataframe(filtered.sort_values(["date", "series_name"], ascending=[False, True]), use_container_width=True)
