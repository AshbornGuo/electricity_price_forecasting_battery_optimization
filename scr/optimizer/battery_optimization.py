import numpy as np
import pandas as pd
import gurobipy as gp
from gurobipy import GRB
import matplotlib.pyplot as plt


"""
Battery Energy Storage Arbitrage Optimization

This module implements a mixed-integer linear programming
(MILP) model using Gurobi to determine optimal battery
charging and discharging schedules based on predicted
day-ahead electricity prices.

Optimization method:
    Deterministic optimization

Objective:
    Maximize predicted net trading profit, considering
    electricity purchase costs, sales revenue, and
    battery degradation costs.

Operational constraints:
    - Battery energy capacity limits
    - Charging and discharging power limits
    - Charging and discharging efficiencies
    - Charging and discharging mutual exclusivity
    - Initial and terminal energy requirements

Inputs:
    - Predicted electricity prices
    - Battery technical and economic parameters

Outputs:
    - Optimal charging and discharging schedules
    - Battery stored energy profile
    - Predicted trading profit and operating costs
    - Optimization statistics

The module also includes a synthetic 24-hour test case
for model verification and result visualization.

This optimization model serves as the core decision-making
component of the predict-then-optimize framework and is
used in subsequent electricity trading backtesting.
"""

##### define parametrs
battery_params = {
    "energy_capacity": 100.0,
    "min_energy": 0.0,
    "max_charging_power": 25.0,
    "max_discharging_power": 25.0,
    "charging_efficiency": 0.95,
    "discharging_efficiency": 0.95,
    "initial_energy": 50.0,
    "final_energy": 50.0,
    "degradation_cost": 5.0,
    "delta_t": 1.0
}

#### optimization module
def optimize_battery(predicted_prices, battery_params):

    predicted_prices = np.asarray(
        predicted_prices, dtype=float
    )

    if (
        predicted_prices.ndim != 1
        or len(predicted_prices) == 0
        or not np.isfinite(predicted_prices).all()
    ):
        raise ValueError("Invalid predicted prices.")

    T = len(predicted_prices)

    # Battery parameters
    E_max = battery_params["energy_capacity"]
    E_min = battery_params["min_energy"]

    P_ch_max = battery_params["max_charging_power"]
    P_dis_max = battery_params["max_discharging_power"]

    eta_ch = battery_params["charging_efficiency"]
    eta_dis = battery_params["discharging_efficiency"]

    E_initial = battery_params["initial_energy"]
    E_final = battery_params["final_energy"]

    c_deg = battery_params["degradation_cost"]
    dt = battery_params["delta_t"]

    # Create optimization model
    model = gp.Model("Battery_Arbitrage")

    model.Params.OutputFlag = 0
    model.Params.MIPGap = 0.0

    # Decision variables
    P_ch = model.addVars(
        T, lb=0, ub=P_ch_max,
        vtype=GRB.CONTINUOUS,
        name="P_ch"
    )

    P_dis = model.addVars(
        T, lb=0, ub=P_dis_max,
        vtype=GRB.CONTINUOUS,
        name="P_dis"
    )

    u = model.addVars(
        T,
        vtype=GRB.BINARY,
        name="u"
    )

    # Objective function
    model.setObjective(
        gp.quicksum(
            (
                predicted_prices[t]
                * (P_dis[t] - P_ch[t])
                - c_deg * (P_ch[t] + P_dis[t])
            ) * dt
            for t in range(T)
        ),
        GRB.MAXIMIZE
    )

    # Energy expression (not a decision variable)
    energy = {}

    for t in range(T):

        energy[t] = E_initial + gp.quicksum(
            (
                eta_ch * P_ch[i]
                - P_dis[i] / eta_dis
            ) * dt
            for i in range(t + 1)
        )

        # Energy capacity constraints
        model.addConstr(
            energy[t] <= E_max,
            name=f"max_energy_{t}"
        )

        model.addConstr(
            energy[t] >= E_min,
            name=f"min_energy_{t}"
        )

        # Charging/discharging mutual exclusivity
        model.addConstr(
            P_ch[t] <= u[t] * P_ch_max,
            name=f"charging_limit_{t}"
        )

        model.addConstr(
            P_dis[t] <= (1 - u[t]) * P_dis_max,
            name=f"discharging_limit_{t}"
        )

    # Terminal energy constraint
    model.addConstr(
        energy[T - 1] == E_final,
        name="terminal_energy"
    )

    # Solve
    model.optimize()

    if model.Status != GRB.OPTIMAL:
        raise RuntimeError(
            f"Optimization failed. Status: {model.Status}"
        )

    # Extract optimal decisions
    charging = np.array([
        P_ch[t].X for t in range(T)
    ])

    discharging = np.array([
        P_dis[t].X for t in range(T)
    ])

    charging_mode = np.array([
        round(u[t].X) for t in range(T)
    ])

    # Calculate stored energy
    stored_energy = E_initial + np.cumsum(
        (
            eta_ch * charging
            - discharging / eta_dis
        ) * dt
    )

    # Calculate economic results
    revenue = predicted_prices * discharging * dt

    purchase_cost = predicted_prices * charging * dt

    degradation_cost = (
        c_deg * (charging + discharging) * dt
    )

    net_profit = (
        revenue - purchase_cost - degradation_cost
    )

    # Save results in a DataFrame
    results = pd.DataFrame({
        "predicted_price": predicted_prices,
        "charging_power": charging,
        "discharging_power": discharging,
        "charging_mode": charging_mode,
        "stored_energy": stored_energy,
        "sales_revenue": revenue,
        "purchase_cost": purchase_cost,
        "degradation_cost": degradation_cost,
        "predicted_profit": net_profit
    })

    summary = {
        "objective_value": model.ObjVal,
        "total_revenue": revenue.sum(),
        "total_purchase_cost": purchase_cost.sum(),
        "total_degradation_cost": degradation_cost.sum(),
        "total_predicted_profit": net_profit.sum(),
        "total_charged_energy": charging.sum() * dt,
        "total_discharged_energy": discharging.sum() * dt,
        "final_energy": stored_energy[-1],
        "num_variables": model.NumVars,
        "num_constraints": model.NumConstrs,
        "solving_time": model.Runtime
    }

    model.dispose()

    return results, summary

##  test data 
if __name__ == "__main__":

    predicted_prices = np.array([
        45, 35, 25, 20, 25, 40,
        70, 110, 130, 100, 65, 30,
        5, -20, -10, 25, 60, 110,
        160, 180, 140, 100, 75, 55
    ], dtype=float)

    results, summary = optimize_battery(
        predicted_prices,
        battery_params
    )

    print("\nOptimization Results:")
    print(results.round(4).to_string())

    print("\nOptimization Summary:")

    for key, value in summary.items():
        print(f"{key}: {value:.4f}")



### Model verification
    tolerance = 1e-6

    assert (
        results["stored_energy"] >=
        battery_params["min_energy"] - tolerance
    ).all()

    assert (
        results["stored_energy"] <=
        battery_params["energy_capacity"] + tolerance
    ).all()

    assert (
        results["charging_power"] >= -tolerance
    ).all()

    assert (
        results["discharging_power"] >= -tolerance
    ).all()

    assert (
        results["charging_power"] <=
        battery_params["max_charging_power"] + tolerance
    ).all()

    assert (
        results["discharging_power"] <=
        battery_params["max_discharging_power"] + tolerance
    ).all()

    # No simultaneous charging and discharging
    assert not (
        (results["charging_power"] > tolerance)
        & (results["discharging_power"] > tolerance)
    ).any()

    # Terminal energy
    assert np.isclose(
        summary["final_energy"],
        battery_params["final_energy"],
        atol=tolerance
    )

    # Objective function verification
    assert np.isclose(
        summary["objective_value"],
        summary["total_predicted_profit"],
        atol=tolerance
    )

    print("\nAll model verification checks passed.")


### plot
    T = len(results)
    hours = np.arange(T)

    fig, axes = plt.subplots(
        3, 1,
        figsize=(12, 10),
        sharex=True
    )

    # Electricity price
    axes[0].plot(
        hours,
        results["predicted_price"],
        marker="o",
        label="Electricity Price"
    )

    axes[0].axhline(0, color="gray", linestyle="--")
    axes[0].set_ylabel("Price (EUR/MWh)")
    axes[0].set_title("Electricity Price")
    axes[0].legend()
    axes[0].grid(alpha=0.3)

    # Charging and discharging power
    axes[1].bar(
        hours,
        -results["charging_power"],
        label="Charging"
    )

    axes[1].bar(
        hours,
        results["discharging_power"],
        label="Discharging"
    )

    axes[1].axhline(0, color="gray")
    axes[1].set_ylabel("Power (MW)")
    axes[1].set_title("Optimal Charging and Discharging")
    axes[1].legend()
    axes[1].grid(alpha=0.3)

    # Stored energy
    energy_profile = np.concatenate([
        [battery_params["initial_energy"]],
        results["stored_energy"].to_numpy()
    ])

    axes[2].plot(
        np.arange(T + 1),
        energy_profile,
        marker="o",
        label="Stored Energy"
    )

    axes[2].axhline(
        battery_params["energy_capacity"],
        linestyle="--",
        label="Maximum Capacity"
    )

    axes[2].axhline(
        battery_params["min_energy"],
        linestyle="--",
        label="Minimum Capacity"
    )

    axes[2].set_ylabel("Energy (MWh)")
    axes[2].set_xlabel("Hour")
    axes[2].set_title("Battery Stored Energy")
    axes[2].legend()
    axes[2].grid(alpha=0.3)

    plt.xticks(np.arange(T + 1))
    plt.tight_layout()
    plt.show()



# Optimization Results:
#     predicted_price  charging_power  discharging_power  charging_mode  stored_energy  sales_revenue  purchase_cost  degradation_cost  predicted_profit
# 0              45.0          0.0000            20.1875              0        28.7500       908.4375         0.0000          100.9375          807.5000
# 1              35.0          0.0000             0.0000              1        28.7500         0.0000         0.0000            0.0000            0.0000
# 2              25.0         25.0000             0.0000              1        52.5000         0.0000       625.0000          125.0000         -750.0000
# 3              20.0         25.0000             0.0000              1        76.2500         0.0000       500.0000          125.0000         -625.0000
# 4              25.0         25.0000             0.0000              1       100.0000         0.0000       625.0000          125.0000         -750.0000
# 5              40.0          0.0000             0.0000              0       100.0000         0.0000         0.0000            0.0000            0.0000
# 6              70.0          0.0000            20.0000              0        78.9474      1400.0000         0.0000          100.0000         1300.0000
# 7             110.0          0.0000            25.0000              0        52.6316      2750.0000         0.0000          125.0000         2625.0000
# 8             130.0          0.0000            25.0000              0        26.3158      3250.0000         0.0000          125.0000         3125.0000
# 9             100.0          0.0000            25.0000              0        -0.0000      2500.0000         0.0000          125.0000         2375.0000
# 10             65.0          0.0000             0.0000              0        -0.0000         0.0000         0.0000            0.0000            0.0000
# 11             30.0          5.2632             0.0000              1         5.0000         0.0000       157.8947           26.3158         -184.2105
# 12              5.0         25.0000             0.0000              1        28.7500         0.0000       125.0000          125.0000         -250.0000
# 13            -20.0         25.0000             0.0000              1        52.5000        -0.0000      -500.0000          125.0000          375.0000
# 14            -10.0         25.0000             0.0000              1        76.2500        -0.0000      -250.0000          125.0000          125.0000
# 15             25.0         25.0000             0.0000              1       100.0000         0.0000       625.0000          125.0000         -750.0000
# 16             60.0          0.0000             0.0000              0       100.0000         0.0000         0.0000            0.0000            0.0000
# 17            110.0          0.0000            17.6250              0        81.4474      1938.7500         0.0000           88.1250         1850.6250
# 18            160.0          0.0000            25.0000              0        55.1316      4000.0000         0.0000          125.0000         3875.0000
# 19            180.0          0.0000            25.0000              0        28.8158      4500.0000         0.0000          125.0000         4375.0000
# 20            140.0          0.0000            25.0000              0         2.5000      3500.0000         0.0000          125.0000         3375.0000
# 21            100.0          0.0000             0.0000              0         2.5000         0.0000         0.0000            0.0000            0.0000
# 22             75.0         25.0000             0.0000              1        26.2500         0.0000      1875.0000          125.0000        -2000.0000
# 23             55.0         25.0000             0.0000              1        50.0000         0.0000      1375.0000          125.0000        -1500.0000

# Optimization Summary:
# objective_value: 17398.9145
# total_revenue: 24747.1875
# total_purchase_cost: 5157.8947
# total_degradation_cost: 2190.3783
# total_predicted_profit: 17398.9145
# total_charged_energy: 230.2632
# total_discharged_energy: 207.8125
# final_energy: 50.0000
# num_variables: 72.0000
# num_constraints: 97.0000
# solving_time: 0.0120

# All model verification checks passed.