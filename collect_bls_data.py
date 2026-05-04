"""
Collect U.S. labor statistics from the Bureau of Labor Statistics API.

Run locally:
    python scripts/collect_bls_data.py

Optional:
    Set BLS_API_KEY as an environment variable if you have a registered BLS API key.
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests

# BLS Public API endpoint
BLS_URL = "https://api.bls.gov/publicAPI/v2/timeseries/data/"

# Series chosen for a healthcare-focused labor dashboard
SERIES = {
    "LNS14000000": "Unemployment Rate",
    "LNS11300000": "Labor Force Participation Rate",
    "CES0000000001": "Total Nonfarm Employment",
    "CES0500000003": "Average Hourly Earnings - Total Private",
    "CES6562000001": "Healthcare Employment",
}

# Pull enough history for the dashboard. BLS API works best with smaller date ranges.
START_YEAR = 2023
END_YEAR = datetime.now().year

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "bls_labor_data.csv"


def fetch_bls_data(start_year: int = START_YEAR, end_year: int = END_YEAR) -> pd.DataFrame:
    """Fetch BLS data and return a clean DataFrame."""
    payload = {
        "seriesid": list(SERIES.keys()),
        "startyear": str(start_year),
        "endyear": str(end_year),
    }

    api_key = os.getenv("BLS_API_KEY")
    if api_key:
        payload["registrationkey"] = api_key

    response = requests.post(
        BLS_URL,
        data=json.dumps(payload),
        headers={"Content-Type": "application/json"},
        timeout=30,
    )
    response.raise_for_status()

    result = response.json()
    if result.get("status") != "REQUEST_SUCCEEDED":
        raise RuntimeError(f"BLS request failed: {result}")

    rows: list[dict] = []
    for series in result["Results"]["series"]:
        series_id = series["seriesID"]
        series_name = SERIES.get(series_id, series_id)

        for item in series["data"]:
            period = item.get("period", "")
            if not period.startswith("M"):
                # Skip annual averages like M13 if returned
                continue

            month = int(period.replace("M", ""))
            if month < 1 or month > 12:
                continue

            date = pd.Timestamp(year=int(item["year"]), month=month, day=1)
            rows.append(
                {
                    "date": date,
                    "year": int(item["year"]),
                    "month": month,
                    "series_id": series_id,
                    "series_name": series_name,
                    "value": float(item["value"]),
                }
            )

    df = pd.DataFrame(rows)
    if df.empty:
        raise RuntimeError("No data was returned from BLS.")

    df = df.sort_values(["series_name", "date"]).reset_index(drop=True)
    df["month_to_month_change"] = df.groupby("series_name")["value"].diff()
    df["percent_change"] = df.groupby("series_name")["value"].pct_change() * 100
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    return df


def main() -> None:
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df = fetch_bls_data()
    df.to_csv(DATA_PATH, index=False)
    print(f"Saved {len(df):,} rows to {DATA_PATH}")
    print(f"Latest date in file: {df['date'].max()}")


if __name__ == "__main__":
    main()
