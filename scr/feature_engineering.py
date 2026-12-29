
import pandas as pd
import numpy as np

"""
Create features for Dutch day-ahead electricity price prediction.

This module reads the processed electricity dataset and creates:
- Time features based on Dutch local time
- Cyclical encodings for hour, day of week, and month
- Lagged electricity prices and rolling price statistics
- Supply and demand features derived from load, wind, and solar forecasts

The resulting dataset is saved to data/processed/features22_25.csv.
"""


def features():

    df = pd.read_csv(
        "data/processed/merged_data22_25.csv",
        index_col=0
    )

    df.index = pd.to_datetime(df.index, utc=True)
    df = df.sort_index()

    # ### Data quality check results
    # print(df.shape)
    # print(df.head())
    # print(df.dtypes)
    # print(df.isna().sum())

    ### Check time continuity

    # print("\nDuplicate timestamps:")
    # print(df.index.duplicated().sum())

    # print("\nTime intervals:")
    # print(df.index.to_series().diff().value_counts())


    ## Create temporal features
    # Temporal features
    local_time = df.index.tz_convert("Europe/Amsterdam")

    df["hour"] = local_time.hour
    df["day_of_week"] = local_time.dayofweek
    df["month"] = local_time.month
    df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)

    # print(df.head())
    # print(df.shape)

    ## Cyclical features
    # Cyclical Encoding

    # Hour
    df["hour_sin"] = np.sin(
        2 * np.pi * df["hour"] / 24
    )

    df["hour_cos"] = np.cos(
        2 * np.pi * df["hour"] / 24
    )

    # Day of week
    df["day_of_week_sin"] = np.sin(
        2 * np.pi * df["day_of_week"] / 7
    )

    df["day_of_week_cos"] = np.cos(
        2 * np.pi * df["day_of_week"] / 7
    )

    # Month
    df["month_sin"] = np.sin(
        2 * np.pi * (df["month"] - 1) / 12
    )

    df["month_cos"] = np.cos(
        2 * np.pi * (df["month"] - 1) / 12
    )

    print(df[[
        "hour",
        "hour_sin",
        "hour_cos"
    ]].head(24))

    # print(df.shape)

    ### Lag features
    # Lag Features
    lags = [24, 48, 72, 168]

    for lag in lags:

        col = f"price_lag_{lag}"

        df[col] = df["price"].shift(lag)

        # Historical timestamp in local time
        historical_time = (
            df.index - pd.Timedelta(hours=lag)
        ).tz_convert("Europe/Amsterdam")

        # Prevent same-day price leakage
        invalid = historical_time.date >= local_time.date

        df.loc[invalid, col] = np.nan

    lag_columns = [
        "price_lag_24",
        "price_lag_48",
        "price_lag_72",
        "price_lag_168"
    ]

    # print(df[["price"] + lag_columns].head(30))

    # print("\nMissing values:")
    # print(df[lag_columns].isna().sum())

    # print("\nDataset shape:")
    # print(df.shape)

    ### Rolling statistical features
    # Rolling Features

    historical_price = df["price"].shift(25)

    windows = [24, 168, 720]

    for window in windows:

        # Rolling mean
        df[f"price_rolling_mean_{window}"] = (
            historical_price.rolling(window).mean()
        )

        # Rolling standard deviation
        df[f"price_rolling_std_{window}"] = (
            historical_price.rolling(window).std()
        )

    # Rolling maximum
    df["price_rolling_max_24"] = (
        historical_price.rolling(24).max()
    )

    # Rolling minimum
    df["price_rolling_min_24"] = (
        historical_price.rolling(24).min()
    )

    rolling_columns = [
        col for col in df.columns
        if col.startswith("price_rolling_")
    ]

    # print("\nRolling Features:")
    # print(df[rolling_columns].iloc[750:760])

    # print("\nMissing values:")
    # print(df[rolling_columns].isna().sum())

    # print("\nDataset shape:")
    # print(df.shape)


    ## Fundamental features derived from supply and demand
    # Total wind generation
    df["wind_total"] = (
        df["wind_offshore_forecast"]
        + df["wind_onshore_forecast"]
    )

    # Total wind and solar generation
    df["renewable_total"] = (
        df["wind_total"]
        + df["solar_forecast"]
    )

    # Residual load
    df["residual_load"] = (
        df["load_forecast"]
        - df["renewable_total"]
    )

    # Renewable generation ratio
    df["renewable_ratio"] = (
        df["renewable_total"]
        / df["load_forecast"].replace(0, np.nan)
    )

    fundamental_columns = [
        "wind_total",
        "renewable_total",
        "residual_load",
        "renewable_ratio"
    ]

    # print("\nFundamental Features:")
    # print(df[fundamental_columns].head(10))

    # print("\nMissing values:")
    # print(df[fundamental_columns].isna().sum())

    # print("\nDataset shape:")
    # print(df.shape)

    ## After completing all feature engineering
    print("\nAll features:")
    print(df.columns.tolist())

    print("\nAll missing values:")
    print(df.isna().sum())

    print("\nFinal dataset shape:")
    print(df.shape)

    df.to_csv("data/processed/features22_25.csv")

    print("\nFeature engineering completed.")

if __name__ == "__main__":
    features()
