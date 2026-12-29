
import pandas as pd
from pathlib import Path

"""
Merge monthly electricity datasets into separate CSV files.

The script combines monthly data from 2022 to 2025 for:
- Day-ahead electricity prices
- Load forecasts
- Wind and solar generation forecasts

Each dataset is sorted by timestamp and saved as a separate CSV file.
"""


def collect_merge():

    def combine_monthly_data(folder):

        # Find all CSV files
        files = sorted(Path(folder).glob("*.csv"))

        # Check the number of files
        if len(files) != 48:
            raise ValueError(
                f"{folder}: expected 48 files, found {len(files)}"
            )

        dataframes = []

        for file in files:

            df = pd.read_csv(file, index_col=0)

            # Convert timestamps to UTC
            df.index = pd.to_datetime(df.index, utc=True)

            dataframes.append(df)

        # Concatenate vertically
        combined = pd.concat(dataframes, axis=0)

        # Sort by timestamp
        combined = combined.sort_index()

        combined.index.name = "timestamp"

        return combined


    # Combine monthly datasets
    prices = combine_monthly_data("data/raw/prices")

    load = combine_monthly_data("data/raw/load")

    renewables = combine_monthly_data("data/raw/renewables")


    # Check dataset shapes
    print("Prices:", prices.shape)
    print("Load:", load.shape)
    print("Renewables:", renewables.shape)


    # Save combined datasets
    prices.to_csv("data/raw/prices22_25.csv")
    load.to_csv("data/raw/load_forecast22_25.csv")
    renewables.to_csv("data/raw/renewables_forecast22_25.csv")

if __name__ == "__main__":
    collect_merge()
