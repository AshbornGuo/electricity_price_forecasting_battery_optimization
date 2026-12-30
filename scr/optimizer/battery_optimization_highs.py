"""
Battery Energy Storage Arbitrage Optimization

This module implements a deterministic mixed-integer linear
programming (MILP) model using the open-source HiGHS solver
to determine optimal battery charging and discharging
schedules based on predicted day-ahead electricity prices.

The mathematical formulation is identical to the original
Gurobi implementation.

This implementation is intended for public dashboard deployment.
"""

import numpy as np
import pandas as pd
import highspy


# Battery parameters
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


# Optimization module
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
    model = highspy.Highs()

    model.setOptionValue("output_flag", False)
    model.setOptionValue("mip_rel_gap", 0.0)
    model.setOptionValue("mip_abs_gap", 0.0)

    # Decision variables
    P_ch = model.addVariables(
        T,
        lb=0.0,
        ub=P_ch_max,
        type=highspy.HighsVarType.kContinuous,
        name_prefix="P_ch"
    )

    P_dis = model.addVariables(
        T,
        lb=0.0,
        ub=P_dis_max,
        type=highspy.HighsVarType.kContinuous,
        name_prefix="P_dis"
    )

    u = model.addVariables(
        T,
        lb=0.0,
        ub=1.0,
        type=highspy.HighsVarType.kInteger,
        name_prefix="u"
    )

    # Objective function
    objective = model.qsum(
        (
            float(predicted_prices[t])
            * (P_dis[t] - P_ch[t])
            - c_deg * (P_ch[t] + P_dis[t])
        ) * dt
        for t in range(T)
    )

    # Energy expression (not a decision variable)
    energy = {}

    for t in range(T):

        energy[t] = E_initial + model.qsum(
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
    model.maximize(objective)

    status = model.getModelStatus()

    if status != highspy.HighsModelStatus.kOptimal:
        raise RuntimeError(
            f"Optimization failed. Status: {status}"
        )

    # Extract optimal decisions
    charging = np.array([
        model.val(P_ch[t]) for t in range(T)
    ])

    discharging = np.array([
        model.val(P_dis[t]) for t in range(T)
    ])

    charging_mode = np.array([
        round(model.val(u[t])) for t in range(T)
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
        "objective_value": model.getObjectiveValue(),
        "total_revenue": revenue.sum(),
        "total_purchase_cost": purchase_cost.sum(),
        "total_degradation_cost": degradation_cost.sum(),
        "total_predicted_profit": net_profit.sum(),
        "total_charged_energy": charging.sum() * dt,
        "total_discharged_energy": discharging.sum() * dt,
        "final_energy": stored_energy[-1],
        "num_variables": model.getNumCol(),
        "num_constraints": model.getNumRow(),
        "solving_time": model.getRunTime()
    }

    return results, summary


# Test data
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

    # Model verification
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
        atol=tolerance,
        rtol=0
    )

    # Objective function verification
    assert np.isclose(
        summary["objective_value"],
        summary["total_predicted_profit"],
        atol=tolerance,
        rtol=0
    )

    print("\nAll model verification checks passed.")