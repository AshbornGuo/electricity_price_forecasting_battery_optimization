
import os
import pandas as pd

"""
Preprocess and merge Dutch electricity datasets from 2022 to 2025.

This script:
- Loads day-ahead prices, load forecasts, and wind and solar forecasts.
- Converts timestamps to UTC and checks for duplicates.
- Resamples forecast data to hourly averages.
- Merges the datasets by timestamp and checks data quality.
- Saves the merged dataset to data/processed/merged_data22_25.csv.
"""


def processing():
    # Read datasets
    prices = pd.read_csv(
        "data/raw/prices22_25.csv", index_col=0
    )

    load = pd.read_csv(
        "data/raw/load_forecast22_25.csv", index_col=0
    )

    renewables = pd.read_csv(
        "data/raw/renewables_forecast22_25.csv", index_col=0
    )

    # Convert timestamps to UTC
    for data in [prices, load, renewables]:
        data.index = pd.to_datetime(data.index, utc=True)

    # Check duplicates before resampling
    for name, data in {
        "prices": prices,
        "load": load,
        "renewables": renewables
    }.items():

        if data.index.has_duplicates:
            raise ValueError(f"Duplicated timestamps in {name}")

    # Resampling
    load_hourly = load.resample("1h").mean()

    renewables_hourly = renewables.resample("1h").mean()

    # Rename columns
    prices.columns = ["price"]

    load_hourly.columns = ["load_forecast"]

    renewables_hourly = renewables_hourly.rename(
        columns={
            "Solar": "solar_forecast",
            "Wind Offshore": "wind_offshore_forecast",
            "Wind Onshore": "wind_onshore_forecast"
        }
    )

    # Merge datasets horizontally
    df = pd.concat(
        [prices, load_hourly, renewables_hourly],
        axis=1,
        join="outer"
    )

    # Align time range
    start = pd.Timestamp(
        "2022-01-01", tz="Europe/Amsterdam"
    )

    end = pd.Timestamp(
        "2026-01-01", tz="Europe/Amsterdam"
    )

    df = df[(df.index >= start) & (df.index < end)]

    df = df.sort_index()

    df.index.name = "timestamp"

    # Data quality check
    print("Shape:", df.shape)

    print("\nMissing values:")
    print(df.isna().sum())

    print("\nDuplicated timestamps:")
    print(df.index.duplicated().sum())

    print("\nTime frequency:")
    print(pd.infer_freq(df.index))

    print("\nDescriptive statistics:")
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 200)
    print(df.describe().T)

    # Check missing timestamps
    expected_index = pd.date_range(
        start=start.tz_convert("UTC"),
        end=end.tz_convert("UTC"),
        freq="1h",
        inclusive="left"
    )

    print("\nMissing timestamps:")
    print(expected_index.difference(df.index))

    # Check incomplete hourly forecasts
    print("\nIncomplete hourly load records:")
    print(load.resample("1h").count().ne(4).sum())

    print("\nIncomplete hourly renewable records:")
    print(renewables.resample("1h").count().ne(4).sum())

    # Save merged dataset
    os.makedirs("data/processed", exist_ok=True)

    df.to_csv("data/processed/merged_data22_25.csv")


    # Count valid 15-minute observations within each hour
    hourly_counts = renewables.resample("1h").count()

    # Identify incomplete hourly records
    incomplete_hours = hourly_counts[
        hourly_counts.ne(4).any(axis=1)
    ]

    print("\nIncomplete renewable hours:")
    print(incomplete_hours)

    print("\nNumber of incomplete hours:")
    print(len(incomplete_hours))

if __name__ == "__main__":
    processing()