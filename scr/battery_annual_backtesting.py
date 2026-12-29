import os
import time
import numpy as np
import pandas as pd

from optimizer.battery_optimization import (
    optimize_battery,
    battery_params
)

def annual_backtest():


    ## Load annual prediction data
    df = pd.read_csv(
        "results/final_testing/test_predictions.csv",
        index_col=0
    )

    df.index = pd.to_datetime(df.index, utc=True)
    df = df.sort_index()

    ## Convert to Dutch local time
    df.index = df.index.tz_convert("Europe/Amsterdam")

    ## Define forecasting models
    forecast_models = [
        "Daily Naive",
        "Weekly Naive",
        "Linear Regression",
        "Random Forest",
        "XGBoost",
        "LightGBM",
        "SARIMA",
        "SARIMAX"
    ]

    ## Keep only the required data
    df = df[["Actual"] + forecast_models].copy()

    ## Check the data
    print("Dataset shape:", df.shape)
    print("Missing values:")
    print(df.isna().sum())

    assert len(df) == 8760
    assert not df.index.duplicated().any()
    assert np.isfinite(df.to_numpy()).all()

    ## Check time continuity
    expected_index = pd.date_range(
        start="2025-01-01",
        end="2026-01-01",
        freq="h",
        tz="Europe/Amsterdam",
        inclusive="left"
    )

    assert df.index.equals(expected_index)


    ## Split annual data into daily groups
    daily_groups = list(df.groupby(df.index.date))

    print("Number of days:", len(daily_groups))

    assert len(daily_groups) == 365

    ## Check the number of periods in each day
    daily_hours = pd.Series([
        len(daily_df)
        for date, daily_df in daily_groups
    ])

    print(daily_hours.value_counts().sort_index())


    ## Define the single-day backtesting function
    def backtest_one_day(
        predicted_prices,
        actual_prices,
        timestamps
    ):

        ## Optimize battery operation using predicted prices
        results, summary = optimize_battery(
            predicted_prices,
            battery_params
        )

        results.index = timestamps

        dt = battery_params["delta_t"]

        ## Add actual prices
        results["actual_price"] = actual_prices

        ## Calculate actual electricity sales revenue
        results["actual_sales_revenue"] = (
            actual_prices
            * results["discharging_power"]
            * dt
        )

        ## Calculate actual electricity purchase cost
        results["actual_purchase_cost"] = (
            actual_prices
            * results["charging_power"]
            * dt
        )

        ## Calculate realized net profit
        results["realized_profit"] = (
            results["actual_sales_revenue"]
            - results["actual_purchase_cost"]
            - results["degradation_cost"]
        )

        return results, summary


    ## Run the annual backtest
    all_hourly_results = []
    all_daily_results = []

    start_time = time.perf_counter()

    for day_number, (date, daily_df) in enumerate(
        daily_groups, start=1
    ):

        ## Extract actual prices for the day
        actual_prices = daily_df["Actual"].to_numpy()

        timestamps = daily_df.index

        ## Calculate the perfect foresight benchmark
        perfect_results, perfect_summary = backtest_one_day(
            actual_prices,
            actual_prices,
            timestamps
        )

        perfect_profit = (
            perfect_results["realized_profit"].sum()
        )

        ## Evaluate all eight forecasting models and perfect foresight
        for model_name in forecast_models + ["Perfect Foresight"]:

            if model_name == "Perfect Foresight":

                results = perfect_results.copy()
                summary = perfect_summary.copy()

            else:

                ## Extract predicted prices for the current model
                predicted_prices = (
                    daily_df[model_name].to_numpy()
                )

                ## Run the single-day backtest
                results, summary = backtest_one_day(
                    predicted_prices,
                    actual_prices,
                    timestamps
                )

            ## Calculate daily economic performance
            predicted_profit = (
                results["predicted_profit"].sum()
            )

            realized_profit = (
                results["realized_profit"].sum()
            )

            opportunity_loss = (
                perfect_profit - realized_profit
            )

            ## Calculate the profit capture ratio
            if perfect_profit > 1e-6:

                profit_capture_ratio = (
                    realized_profit / perfect_profit * 100
                )

            else:

                profit_capture_ratio = np.nan

            ## Check the theoretical profit upper bound
            assert realized_profit <= perfect_profit + 1e-5

            ## Store hourly optimization decisions
            results["Model"] = model_name
            results["Date"] = date

            all_hourly_results.append(results)

            ## Store daily economic performance
            all_daily_results.append({

                "Date": date,

                "Model": model_name,

                "Number_of_Periods": len(daily_df),

                "Predicted_Profit": predicted_profit,

                "Realized_Profit": realized_profit,

                "Perfect_Foresight_Profit": perfect_profit,

                "Opportunity_Loss": opportunity_loss,

                "Profit_Capture_Ratio": profit_capture_ratio,

                "Actual_Sales_Revenue":
                    results["actual_sales_revenue"].sum(),

                "Actual_Purchase_Cost":
                    results["actual_purchase_cost"].sum(),

                "Degradation_Cost":
                    summary["total_degradation_cost"],

                "Charged_Energy":
                    summary["total_charged_energy"],

                "Discharged_Energy":
                    summary["total_discharged_energy"],

                "Final_Energy":
                    summary["final_energy"],

                "Solving_Time_Seconds":
                    summary["solving_time"]
            })

        ## Display progress
        if day_number % 30 == 0 or day_number == 365:

            elapsed = time.perf_counter() - start_time

            print(
                f"Completed {day_number}/365 days "
                f"| Elapsed: {elapsed:.2f} seconds"
            )


    ## Combine and save annual backtesting results
    ## Combine hourly optimization results
    hourly_results = pd.concat(all_hourly_results)

    hourly_results.index.name = "Timestamp"

    ## Combine daily economic performance
    daily_results = pd.DataFrame(all_daily_results)

    daily_results["Date"] = pd.to_datetime(
        daily_results["Date"]
    )

    ## Check the number of results
    assert len(hourly_results) == 8760 * 9
    assert len(daily_results) == 365 * 9

    print("\nHourly results shape:")
    print(hourly_results.shape)

    print("\nDaily results shape:")
    print(daily_results.shape)

    ## Create the output directory
    output_dir = "results/battery_backtesting/annual"

    os.makedirs(output_dir, exist_ok=True)

    ## Save hourly optimization decisions
    hourly_results.to_csv(
        f"{output_dir}/hourly_dispatch.csv"
    )

    ## Save daily economic performance
    daily_results.to_csv(
        f"{output_dir}/daily_profit.csv",
        index=False
    )

    ## Calculate total runtime
    total_time = time.perf_counter() - start_time

    print("\nAnnual backtesting completed.")

    print(
        f"Total runtime: {total_time:.2f} seconds"
    )

    print(daily_results.head(9).round(2).to_string())

if __name__ == "__main__":
    annual_backtest()

## Results for the first day of 2025
#  Date              Model  Number_of_Periods  Predicted_Profit  Realized_Profit  Perfect_Foresight_Profit  Opportunity_Loss  Profit_Capture_Ratio  Actual_Sales_Revenue  Actual_Purchase_Cost  Degradation_Cost  Charged_Energy  Discharged_Energy  Final_Energy  Solving_Time_Seconds
# 0 2025-01-01        Daily Naive                 24          11527.59           -11.11                   5649.53           5660.64                 -0.20               5423.34               3719.04           1715.41          180.33             162.75          50.0                  0.00
# 1 2025-01-01       Weekly Naive                 24           1059.43          3537.09                   5649.53           2112.44                 62.61               4136.75                 99.00            500.66           52.63              47.50          50.0                  0.00
# 2 2025-01-01  Linear Regression                 24           6075.32           433.27                   5649.53           5216.25                  7.67               4110.00               2411.91           1264.82          132.96             120.00          50.0                  0.00
# 3 2025-01-01      Random Forest                 24           6738.19          -456.61                   5649.53           6106.14                 -8.08               4632.93               3586.91           1502.63          157.96             142.56          50.0                  0.00
# 4 2025-01-01            XGBoost                 24           4242.67          1099.32                   5649.53           4550.21                 19.46               5903.17               3564.72           1239.13          130.26             117.56          50.0                  0.02
# 5 2025-01-01           LightGBM                 24           4808.33            85.41                   5649.53           5564.12                  1.51               6182.00               4779.07           1317.52          138.50             125.00          50.0                  0.00
# 6 2025-01-01             SARIMA                 24           5529.05          3424.26                   5649.53           2225.27                 60.61               6965.25               2539.67           1001.32          105.26              95.00          50.0                  0.00
# 7 2025-01-01            SARIMAX                 24           5044.30          3629.02                   5649.53           2020.50                 64.24               7305.75               2411.91           1264.82          132.96             120.00          50.0                  0.00
# 8 2025-01-01  Perfect Foresight                 24           5649.53          5649.53                   5649.53              0.00                100.00              10120.22               2967.40           1503.29          158.03             142.62          50.0                  0.00