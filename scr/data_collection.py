
import os
import time
import pandas as pd
from dotenv import load_dotenv
from entsoe import EntsoePandasClient

"""
Download Dutch electricity data from ENTSO-E for 2022–2025:
- Day-ahead electricity prices
- Load forecasts
- Wind and solar generation forecasts

If downloading all the data takes too long or fails, try downloading it one year or one month at a time.
"""



def collect_data():
    load_dotenv()

    client = EntsoePandasClient(
        api_key=os.getenv("ENTSOE_API_KEY")
    )

    country_code = "NL"

    start = pd.Timestamp(
        "2022-01-01", tz="Europe/Amsterdam"
    )

    end = pd.Timestamp(
        "2023-01-01", tz="Europe/Amsterdam"
    )

    # Generate monthly boundaries
    months = pd.date_range(start=start, end=end, freq="MS")

    # Create folders
    os.makedirs("data/raw/prices", exist_ok=True)
    os.makedirs("data/raw/load", exist_ok=True)
    os.makedirs("data/raw/renewables", exist_ok=True)

    # Download data month by month
    for i in range(len(months) - 1):

        month_start = months[i]
        month_end = months[i + 1]

        month_name = month_start.strftime("%Y_%m")

        print(f"\nDownloading {month_name}...")

        datasets = {
            "prices": client.query_day_ahead_prices,
            "load": client.query_load_forecast,
            "renewables": client.query_wind_and_solar_forecast
        }

        for name, query in datasets.items():

            filepath = f"data/raw/{name}/{month_name}.csv"

            # Skip previously downloaded files
            if os.path.exists(filepath):
                print(f"Skipping {filepath}: already exists")
                continue

            try:
                print(f"Downloading {name}...")

                data = query(
                    country_code,
                    start=month_start,
                    end=month_end
                )

                # Remove records outside the requested period
                data = data[
                    (data.index >= month_start) &
                    (data.index < month_end)
                ]

                if data.empty:
                    raise ValueError("Empty dataset")

                data.to_csv(filepath + ".tmp")
                os.replace(filepath + ".tmp", filepath)

                print(f"Saved: {filepath}")
                print(f"Shape: {data.shape}")

                time.sleep(3)

            except Exception as e:
                print(f"Failed: {filepath}")
                print(e)

    print("\nDownload loop finished.")


if __name__ == "__main__":
    collect_data()