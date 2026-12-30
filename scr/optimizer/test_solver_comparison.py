import numpy as np
import pandas as pd

from battery_optimization import (
    optimize_battery as optimize_gurobi,
    battery_params
)

from battery_optimization_highs import (
    optimize_battery as optimize_highs
)

# Load electricity price predictions
df = pd.read_csv(
    "results/final_testing/test_predictions.csv",
    index_col=0
)

df.index = pd.to_datetime(df.index, utc=True)
df.index = df.index.tz_convert("Europe/Amsterdam")

# Select representative trading days
test_dates = [
    "2025-01-01",
    "2025-03-30",
    "2025-06-15",
    "2025-10-26",
    "2025-12-31"
]

forecast_models = [
    "SARIMAX",
    "Random Forest",
    "XGBoost",
    "Actual"
]

comparison = []

for date in test_dates:

    daily_data = df.loc[date]

    for forecast_model in forecast_models:

        prices = daily_data[forecast_model].to_numpy()

        _, gurobi_summary = optimize_gurobi(
            prices, battery_params
        )

        _, highs_summary = optimize_highs(
            prices, battery_params
        )

        gurobi_profit = gurobi_summary["objective_value"]
        highs_profit = highs_summary["objective_value"]

        difference = abs(gurobi_profit - highs_profit)

        comparison.append({
            "Date": date,
            "Model": forecast_model,
            "Periods": len(prices),
            "Gurobi_Profit": gurobi_profit,
            "HiGHS_Profit": highs_profit,
            "Absolute_Difference": difference,
            "Gurobi_Time": gurobi_summary["solving_time"],
            "HiGHS_Time": highs_summary["solving_time"]
        })

        assert np.isclose(
            gurobi_profit,
            highs_profit,
            atol=1e-4,
            rtol=0
        ), f"Objective mismatch: {date}, {forecast_model}"

comparison_df = pd.DataFrame(comparison)

print(comparison_df.round(6).to_string(index=False))

print("\nMaximum objective difference:")
print(comparison_df["Absolute_Difference"].max())

print("\nAll solver comparison checks passed.")