from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

"""
Perform exploratory data analysis on Dutch electricity data from 2022 to 2024.

This module reads the processed hourly dataset and analyzes:
- Electricity price distributions and extreme prices
- Price trends and patterns by hour, weekday, month, and year
- Correlations between prices, load forecasts, and renewable forecasts
- Electricity price autocorrelation
- The relationship between residual load and electricity prices

The analysis also checks for missing values and saves the generated figures
to the results/analysis_2022_2024 folder.
"""


def raw_analysis():

    ### Load data


    df = pd.read_csv(
        "data/processed/merged_data22_25.csv",
        index_col=0
    )

    # Convert the time index to UTC and sort chronologically
    df.index = pd.to_datetime(df.index, utc=True)
    df = df.sort_index()

    # Convert to Dutch local time
    df.index = df.index.tz_convert("Europe/Amsterdam")



    ### Set the analysis period

    # Include 2022-01-01 00:00
    start_date = pd.Timestamp(
        "2022-01-01",
        tz="Europe/Amsterdam"
    )

    # Exclude 2025-01-01 00:00
    end_date = pd.Timestamp(
        "2025-01-01",
        tz="Europe/Amsterdam"
    )

    df = df.loc[
        (df.index >= start_date)
        & (df.index < end_date)
    ].copy()

    if df.empty:
        raise ValueError(
            "No data available for the selected time range; please check the dates and data files."
        )

    print("=" * 60)
    print("Analysis period")
    print("=" * 60)

    print("Start:", df.index.min())
    print("End:", df.index.max())

    print("\nFirst rows:")
    print(df.head())

    print("\nDataset shape:")
    print(df.shape)

    print("\nMissing values:")
    print(df.isna().sum())

    ## Create the folder for saved figures


    figure_folder = Path("results/analysis_2022_2024")

    figure_folder.mkdir(
        parents=True,
        exist_ok=True
    )


    def save_and_show(filename):
        """
        Save the current figure, then display and close it.

        Parameters
        ----------
        filename : str
            Figure filename, e.g. "01_price_distribution.png".
        """

        output_path = figure_folder / filename

        plt.tight_layout()

        plt.savefig(
            output_path,
            dpi=300,
            bbox_inches="tight"
        )

        plt.show()

        plt.close()

        print(f"Figure saved: {output_path}")

    ## Electricity price distribution

    plt.figure(figsize=(10, 5))

    sns.histplot(
        df["price"],
        bins=100,
        kde=True
    )

    plt.xlabel("Electricity Price (EUR/MWh)")
    plt.ylabel("Frequency")

    plt.title(
        "Day-ahead Electricity Price Distribution (2022–2024)"
    )

    save_and_show(
        "01_price_distribution.png"
    )

    ## Extreme electricity price analysis

    negative_prices = df[
        df["price"] < 0
    ]

    valid_price_count = df["price"].count()

    print("\n" + "=" * 60)
    print("Extreme price analysis")
    print("=" * 60)

    print("Total rows:", len(df))

    print("Valid price observations:", valid_price_count)

    print("Negative price hours:", len(negative_prices))

    if valid_price_count > 0:

        negative_percentage = (
            len(negative_prices)
            / valid_price_count
            * 100
        )

        print(
            "Negative price percentage:",
            f"{negative_percentage:.2f}%"
        )

    else:

        print("Negative price percentage: unavailable")

    print("Minimum price:", df["price"].min())
    print("Maximum price:", df["price"].max())

    print("\nNegative price hours by year:")

    print(
        negative_prices.groupby(
            negative_prices.index.year
        ).size()
    )


    ## Electricity price time series

    plt.figure(figsize=(14, 5))

    plt.plot(
        df.index,
        df["price"],
        linewidth=0.5,
        alpha=0.5,
        label="Hourly price"
    )

    # 168 hours = 7 days
    plt.plot(
        df.index,
        df["price"].rolling(
            window=168
        ).mean(),
        linewidth=1.5,
        label="7-day rolling mean"
    )

    plt.xlabel("Date")
    plt.ylabel("Price (EUR/MWh)")

    plt.title(
        "Electricity Price from 2022 to 2024"
    )

    plt.legend()

    save_and_show(
        "02_price_time_series.png"
    )


    ## Add time features


    df["hour"] = df.index.hour

    # Monday = 0, Sunday = 6
    df["day_of_week"] = df.index.dayofweek

    df["month"] = df.index.month
    df["year"] = df.index.year


    ## Time-based periodicity analysis

    ## Average electricity price by hour-

    hourly_price = df.groupby(
        "hour"
    )["price"].mean()

    plt.figure(figsize=(10, 5))

    hourly_price.plot(
        marker="o"
    )

    plt.xticks(range(24))

    plt.xlabel("Hour of Day")
    plt.ylabel("Average Price (EUR/MWh)")

    plt.title(
        "Average Electricity Price by Hour"
    )

    plt.grid(alpha=0.3)

    save_and_show(
        "03_average_price_by_hour.png"
    )

    ## Average electricity price by weekday


    weekly_price = df.groupby(
        "day_of_week"
    )["price"].mean()

    # Ensure the order is Monday to Sunday
    weekly_price = weekly_price.reindex(
        range(7)
    )

    weekly_price.index = [
        "Mon",
        "Tue",
        "Wed",
        "Thu",
        "Fri",
        "Sat",
        "Sun"
    ]

    plt.figure(figsize=(9, 5))

    weekly_price.plot(
        kind="bar"
    )

    plt.xlabel("Day of Week")
    plt.ylabel("Average Price (EUR/MWh)")

    plt.title(
        "Average Electricity Price by Day of Week"
    )

    plt.xticks(rotation=0)

    save_and_show(
        "04_average_price_by_weekday.png"
    )


    ## Average electricity price by month across all years

    monthly_price_all_years = df.groupby(
        "month"
    )["price"].mean()

    monthly_price_all_years = monthly_price_all_years.reindex(
        range(1, 13)
    )

    plt.figure(figsize=(10, 5))

    monthly_price_all_years.plot(
        kind="bar"
    )

    plt.xlabel("Month")
    plt.ylabel("Average Price (EUR/MWh)")

    plt.title(
        "Average Electricity Price by Month"
    )

    plt.xticks(rotation=0)

    save_and_show(
        "05_average_price_by_month.png"
    )

    ## Average monthly electricity price by year

    monthly_price_by_year = df.groupby(
        ["month", "year"]
    )["price"].mean()

    # Convert years into separate columns
    monthly_price_by_year = monthly_price_by_year.unstack()

    print("\n" + "=" * 60)
    print("Average monthly price by year")
    print("=" * 60)

    print(monthly_price_by_year)

    monthly_price_by_year.plot(
        kind="line",
        marker="o",
        figsize=(12, 6)
    )

    plt.xlabel("Month")
    plt.ylabel("Average Price (EUR/MWh)")

    plt.title(
        "Average Monthly Electricity Price by Year"
    )

    plt.xticks(range(1, 13))

    plt.legend(
        title="Year"
    )

    plt.grid(alpha=0.3)

    save_and_show(
        "06_monthly_price_by_year.png"
    )


    ## Correlation analysis

    columns = [
        "price",
        "load_forecast",
        "solar_forecast",
        "wind_offshore_forecast",
        "wind_onshore_forecast"
    ]

    correlation = df[columns].corr()

    print("\n" + "=" * 60)
    print("Correlation matrix")
    print("=" * 60)

    print(correlation)

    plt.figure(figsize=(10, 7))

    sns.heatmap(
        correlation,
        annot=True,
        cmap="coolwarm",
        fmt=".2f",
        vmin=-1,
        vmax=1
    )

    plt.title("Correlation Matrix")

    save_and_show(
        "07_correlation_matrix.png"
    )

    ## Autocorrelation analysis

    # Analyze lags from 1 to 168 hours
    lags = range(1, 169)

    autocorrelations = [
        df["price"].autocorr(lag=lag)
        for lag in lags
    ]

    plt.figure(figsize=(12, 5))

    plt.plot(
        lags,
        autocorrelations
    )

    plt.axvline(
        24,
        color="red",
        linestyle="--",
        label="24h"
    )

    plt.axvline(
        168,
        color="green",
        linestyle="--",
        label="168h"
    )

    plt.xlabel("Lag (Hours)")
    plt.ylabel("Autocorrelation")

    plt.title(
        "Electricity Price Autocorrelation"
    )

    plt.legend()

    save_and_show(
        "08_price_autocorrelation.png"
    )

    print("\n" + "=" * 60)
    print("Selected autocorrelations")
    print("=" * 60)

    for lag in [1, 12, 24, 48, 72, 168]:

        print(
            f"Lag {lag}:",
            df["price"].autocorr(lag=lag)
        )


    ## Residual load analysis

    df["renewable_total"] = (
        df["solar_forecast"]
        + df["wind_offshore_forecast"]
        + df["wind_onshore_forecast"]
    )

    df["residual_load"] = (
        df["load_forecast"]
        - df["renewable_total"]
    )

    print("\n" + "=" * 60)
    print("Residual load analysis")
    print("=" * 60)

    print(
        "Residual load correlation:",
        df["residual_load"].corr(
            df["price"]
        )
    )

    plt.figure(figsize=(10, 6))

    plt.scatter(
        df["residual_load"],
        df["price"],
        alpha=0.15,
        s=5
    )

    plt.xlabel("Residual Load (MW)")
    plt.ylabel("Electricity Price (EUR/MWh)")

    plt.title(
        "Residual Load vs Electricity Price"
    )

    save_and_show(
        "09_residual_load_vs_price.png"
    )



    print("\n" + "=" * 60)
    print("raw data analysis completed")
    print("=" * 60)

    print(
        f"All figures have been saved to: {figure_folder}"
    )



if __name__ == "__main__":
    raw_analysis()