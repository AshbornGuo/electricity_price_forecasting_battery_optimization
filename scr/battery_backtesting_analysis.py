import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

"""
Analyze and visualize the annual economic performance of battery backtesting results.
"""

def analysis():


    ## Load annual backtesting results
    daily_results = pd.read_csv(
        "results/battery_backtesting/annual/daily_profit.csv"
    )

    hourly_results = pd.read_csv(
        "results/battery_backtesting/annual/hourly_dispatch.csv"
    )

    daily_results["Date"] = pd.to_datetime(
        daily_results["Date"]
    )

    ## Check dataset sizes
    print("Daily results shape:")
    print(daily_results.shape)

    print("\nHourly results shape:")
    print(hourly_results.shape)

    ## Check the date range
    print("\nDate range:")
    print(daily_results["Date"].min())
    print(daily_results["Date"].max())

    ## Check the number of backtesting days for each model
    print("\nNumber of days per model:")
    print(daily_results.groupby("Model")["Date"].nunique())

    ## Check the number of backtesting hours for each model
    print("\nNumber of hours per model:")
    print(hourly_results.groupby("Model").size())

    ## Check for duplicate records
    print("\nDuplicate daily records:")
    print(
        daily_results.duplicated(
            subset=["Date", "Model"]
        ).sum()
    )


    ## Analyze financial performance

    ## Create the output directory
    import os

    output_dir = "results/battery_backtesting/analysis"

    os.makedirs(output_dir, exist_ok=True)

    model_names = [
        "Daily Naive",
        "Weekly Naive",
        "Linear Regression",
        "Random Forest",
        "XGBoost",
        "LightGBM",
        "SARIMA",
        "SARIMAX",
        "Perfect Foresight"
    ]

    ## Calculate annual perfect foresight profit
    perfect_annual_profit = daily_results.loc[
        daily_results["Model"] == "Perfect Foresight",
        "Realized_Profit"
    ].sum()

    print(
        f"Annual Perfect Foresight Profit: "
        f"{perfect_annual_profit:.2f} EUR"
    )

    ## Calculate annual economic performance for each method
    annual_results = []

    for model_name in model_names:

        model_df = daily_results.loc[
            daily_results["Model"] == model_name
        ].sort_values("Date").copy()

        profits = model_df["Realized_Profit"]

        ## Profitability
        annual_profit = profits.sum()

        annual_predicted_profit = (
            model_df["Predicted_Profit"].sum()
        )

        average_daily_profit = profits.mean()

        best_daily_profit = profits.max()

        worst_daily_profit = profits.min()

        ## Profit stability
        daily_profit_std = profits.std()

        profitable_days = (profits > 1e-6).sum()

        loss_making_days = (profits < -1e-6).sum()

        zero_profit_days = (
            profits.abs() <= 1e-6
        ).sum()

        profitable_days_ratio = (
            profitable_days / len(profits) * 100
        )

        ## Maximum drawdown
        cumulative_profit = np.concatenate([
            [0.0],
            profits.cumsum().to_numpy()
        ])

        running_max = np.maximum.accumulate(
            cumulative_profit
        )

        drawdown = running_max - cumulative_profit

        maximum_drawdown = drawdown.max()

        ## Compare with perfect foresight
        opportunity_loss = (
            perfect_annual_profit - annual_profit
        )

        if perfect_annual_profit > 1e-6:

            profit_capture_ratio = (
                annual_profit
                / perfect_annual_profit * 100
            )

            profit_gap = (
                opportunity_loss
                / perfect_annual_profit * 100
            )

        else:

            profit_capture_ratio = np.nan
            profit_gap = np.nan

        ## Battery operating performance
        total_sales_revenue = (
            model_df["Actual_Sales_Revenue"].sum()
        )

        total_purchase_cost = (
            model_df["Actual_Purchase_Cost"].sum()
        )

        total_degradation_cost = (
            model_df["Degradation_Cost"].sum()
        )

        total_charged_energy = (
            model_df["Charged_Energy"].sum()
        )

        total_discharged_energy = (
            model_df["Discharged_Energy"].sum()
        )

        ## Store the results
        annual_results.append({

            "Model": model_name,

            "Annual_Net_Profit": annual_profit,

            "Annual_Predicted_Profit":
                annual_predicted_profit,

            "Average_Daily_Profit":
                average_daily_profit,

            "Best_Daily_Profit":
                best_daily_profit,

            "Worst_Daily_Profit":
                worst_daily_profit,

            "Daily_Profit_Std":
                daily_profit_std,

            "Profitable_Days":
                profitable_days,

            "Loss_Making_Days":
                loss_making_days,

            "Zero_Profit_Days":
                zero_profit_days,

            "Profitable_Days_Ratio":
                profitable_days_ratio,

            "Maximum_Drawdown":
                maximum_drawdown,

            "Profit_Capture_Ratio":
                profit_capture_ratio,

            "Opportunity_Loss":
                opportunity_loss,

            "Profit_Gap":
                profit_gap,

            "Total_Sales_Revenue":
                total_sales_revenue,

            "Total_Purchase_Cost":
                total_purchase_cost,

            "Total_Degradation_Cost":
                total_degradation_cost,

            "Total_Charged_Energy":
                total_charged_energy,

            "Total_Discharged_Energy":
                total_discharged_energy
        })

    ## Organize and save the performance results
    annual_results = pd.DataFrame(annual_results)

    annual_results = annual_results.sort_values(
        "Annual_Net_Profit",
        ascending=False
    ).reset_index(drop=True)

    annual_results.to_csv(
        f"{output_dir}/annual_performance.csv",
        index=False
    )

    print("\nAnnual Economic Performance:")

    print(
        annual_results[[
            "Model",
            "Annual_Net_Profit",
            "Average_Daily_Profit",
            "Daily_Profit_Std",
            "Profitable_Days_Ratio",
            "Maximum_Drawdown",
            "Profit_Capture_Ratio",
            "Opportunity_Loss"
        ]].round(2).to_string(index=False)
    )

    ## Visualize annual economic performance

    ## Cumulative profit
    plt.figure(figsize=(14, 7))

    for model_name in model_names:

        model_df = daily_results.loc[
            daily_results["Model"] == model_name
        ].sort_values("Date")

        cumulative_profit = (
            model_df["Realized_Profit"].cumsum()
        )

        plt.plot(
            model_df["Date"],
            cumulative_profit,
            label=model_name,
            linestyle=(
                "--" if model_name == "Perfect Foresight"
                else "-"
            ),
            linewidth=(
                2.5 if model_name == "Perfect Foresight"
                else 1.5
            )
        )

    plt.axhline(0, color="gray", linestyle=":")

    plt.xlabel("Date")
    plt.ylabel("Cumulative Net Profit (EUR)")
    plt.title("Cumulative Battery Arbitrage Profit - 2025")

    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        f"{output_dir}/01_cumulative_profit.png",
        dpi=300
    )

    plt.show()

    ## Annual net profit comparison
    plot_df = annual_results.sort_values(
        "Annual_Net_Profit"
    )

    plt.figure(figsize=(11, 6))

    bars = plt.barh(
        plot_df["Model"],
        plot_df["Annual_Net_Profit"]
    )

    plt.bar_label(
        bars,
        fmt="%.0f",
        padding=4
    )

    plt.axvline(0, color="gray")
    plt.xlabel("Annual Net Profit (EUR)")
    plt.title("Annual Net Profit Comparison - 2025")

    plt.grid(axis="x", alpha=0.3)
    plt.margins(x=0.15)
    plt.tight_layout()

    plt.savefig(
        f"{output_dir}/02_annual_profit.png",
        dpi=300
    )

    plt.show()

    ## Monthly profit comparison
    daily_results["Month"] = (
        daily_results["Date"].dt.month
    )

    monthly_results = daily_results.pivot_table(
        index="Month",
        columns="Model",
        values="Realized_Profit",
        aggfunc="sum"
    )

    monthly_results = monthly_results[model_names]

    monthly_results.to_csv(
        f"{output_dir}/monthly_profit.csv"
    )

    plt.figure(figsize=(14, 7))

    for model_name in model_names:

        plt.plot(
            monthly_results.index,
            monthly_results[model_name],
            marker="o",
            label=model_name,
            linestyle=(
                "--" if model_name == "Perfect Foresight"
                else "-"
            )
        )

    plt.axhline(0, color="gray", linestyle=":")

    plt.xticks(range(1, 13))
    plt.xlabel("Month")
    plt.ylabel("Monthly Net Profit (EUR)")
    plt.title("Monthly Battery Arbitrage Profit - 2025")

    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        f"{output_dir}/03_monthly_profit.png",
        dpi=300
    )

    plt.show()

    ## Daily profit distribution
    import seaborn as sns

    plt.figure(figsize=(13, 7))

    sns.boxplot(
        data=daily_results,
        x="Realized_Profit",
        y="Model",
        order=model_names
    )

    plt.axvline(
        0,
        color="red",
        linestyle="--"
    )

    plt.xlabel("Daily Net Profit (EUR)")
    plt.ylabel("Model")
    plt.title("Daily Profit Distribution - 2025")

    plt.grid(axis="x", alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        f"{output_dir}/04_daily_profit_distribution.png",
        dpi=300
    )

    plt.show()

    ## Annual profit capture ratio
    plot_df = annual_results.sort_values(
        "Profit_Capture_Ratio"
    )

    plt.figure(figsize=(11, 6))

    bars = plt.barh(
        plot_df["Model"],
        plot_df["Profit_Capture_Ratio"]
    )

    plt.bar_label(
        bars,
        fmt="%.2f%%",
        padding=4
    )

    plt.axvline(
        100,
        color="gray",
        linestyle="--",
        label="Perfect Foresight"
    )

    plt.xlabel("Profit Capture Ratio (%)")
    plt.title("Annual Profit Capture Ratio - 2025")

    plt.legend()
    plt.grid(axis="x", alpha=0.3)
    plt.margins(x=0.15)
    plt.tight_layout()

    plt.savefig(
        f"{output_dir}/05_profit_capture_ratio.png",
        dpi=300
    )

    plt.show()

    ## Compare predicted and realized profit
    plot_df = annual_results.loc[
        annual_results["Model"] != "Perfect Foresight"
    ].copy()

    x = np.arange(len(plot_df))

    width = 0.35

    plt.figure(figsize=(14, 6))

    plt.bar(
        x - width / 2,
        plot_df["Annual_Predicted_Profit"],
        width,
        label="Predicted Profit"
    )

    plt.bar(
        x + width / 2,
        plot_df["Annual_Net_Profit"],
        width,
        label="Realized Profit"
    )

    plt.axhline(0, color="gray")

    plt.xticks(
        x,
        plot_df["Model"],
        rotation=30,
        ha="right"
    )

    plt.ylabel("Annual Profit (EUR)")
    plt.title("Predicted vs Realized Annual Profit - 2025")

    plt.legend()
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        f"{output_dir}/06_predicted_vs_realized.png",
        dpi=300
    )

    plt.show()

    ## Profit-risk trade-off
    plot_df = annual_results.loc[
        annual_results["Model"] != "Perfect Foresight"
    ]

    plt.figure(figsize=(11, 7))

    for _, row in plot_df.iterrows():

        plt.scatter(
            row["Maximum_Drawdown"],
            row["Annual_Net_Profit"],
            s=100
        )

        plt.annotate(
            row["Model"],
            (
                row["Maximum_Drawdown"],
                row["Annual_Net_Profit"]
            ),
            xytext=(6, 6),
            textcoords="offset points"
        )

    plt.xlabel("Maximum Drawdown (EUR)")
    plt.ylabel("Annual Net Profit (EUR)")
    plt.title("Profit-Risk Trade-off - 2025")

    plt.grid(alpha=0.3)
    plt.margins(0.15)
    plt.tight_layout()

    plt.savefig(
        f"{output_dir}/07_profit_risk_tradeoff.png",
        dpi=300
    )

    plt.show()


if __name__ == "__main__":
    analysis()


## Example output
# Annual Perfect Foresight Profit: 2910996.97 EUR

# Annual Economic Performance:
#             Model  Annual_Net_Profit  Average_Daily_Profit  Daily_Profit_Std  Profitable_Days_Ratio  Maximum_Drawdown  Profit_Capture_Ratio  Opportunity_Loss
# Perfect Foresight         2910996.97               7975.33           5192.36                 100.00              0.00                100.00              0.00
#           SARIMAX         2639689.66               7232.03           5149.90                  97.53           1199.65                 90.68         271307.31
#          LightGBM         2638376.02               7228.43           5254.17                  97.81           1412.59                 90.63         272620.95
#           XGBoost         2635284.12               7219.96           5209.42                  97.53           1250.03                 90.53         275712.85
#     Random Forest         2618747.89               7174.65           5216.67                  98.08           1111.03                 89.96         292249.08
# Linear Regression         2586251.30               7085.62           5134.04                  97.53           1437.69                 88.84         324745.67
#            SARIMA         2552172.81               6992.25           5101.09                  95.89           1434.42                 87.67         358824.16
#      Weekly Naive         2411294.53               6606.29           5176.28                  95.34           3647.79                 82.83         499702.44
#       Daily Naive         2352616.67               6445.53           5198.03                  92.88          11037.06                 80.82         558380.30