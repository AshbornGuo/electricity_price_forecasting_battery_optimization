"""
Battery Optimization Dashboard

This module provides an interactive interface for
battery arbitrage optimization using predicted electricity
prices and user-defined battery parameters.

It compares predicted profit, realized profit, and
the perfect foresight benchmark.
"""

from pathlib import Path
from datetime import date

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from dashboard.translations import t, translate_model

# from scr.optimizer.battery_optimization import optimize_battery
from scr.optimizer.battery_optimization_highs import optimize_battery


# Project paths
ROOT = Path(__file__).resolve().parents[1]

PREDICTION_PATH = (
    ROOT / "results/final_testing/test_predictions.csv"
)

TZ = "Europe/Amsterdam"


# Load electricity price predictions
@st.cache_data
def load_predictions():

    df = pd.read_csv(
        PREDICTION_PATH,
        index_col=0
    )

    df.index = pd.to_datetime(
        df.index,
        utc=True
    ).tz_convert(TZ)

    return df.sort_index()


predictions_df = load_predictions()

models = [
    column for column in predictions_df.columns
    if column not in ["Actual", "Common_Evaluation"]
]


# Page title
st.title(t("optimization_title"))

st.caption(
    t("optimization_caption")
)

st.markdown(
    t("optimization_description")
)

st.divider()


# Trading and battery configuration
with st.form("optimization_form"):

    st.subheader(t("trading_configuration"))

    col1, col2 = st.columns(2)

    with col1:

        selected_model = st.selectbox(
            t("forecasting_model"),
            options=models,
            index=models.index("SARIMAX"),
            format_func=translate_model,
            key="optimization_selected_model"
        )

    with col2:

        selected_date = st.date_input(
            t("delivery_date"),
            value=date(2025, 1, 1),
            min_value=date(2025, 1, 1),
            max_value=date(2025, 12, 31),
            key="optimization_selected_date"
        )

    st.divider()

    st.subheader(t("battery_configuration"))

    col1, col2 = st.columns(2)

    with col1:

        capacity = st.number_input(
            t("energy_capacity"),
            min_value=10.0,
            max_value=1000.0,
            value=100.0,
            step=10.0,
            key="optimization_capacity"
        )

        charging_power = st.number_input(
            t("max_charging_power"),
            min_value=1.0,
            max_value=500.0,
            value=25.0,
            step=5.0,
            key="optimization_charging_power"
        )

        charging_efficiency = st.slider(
            t("charging_efficiency"),
            min_value=50,
            max_value=100,
            value=95,
            key="optimization_charging_efficiency"
        )

        initial_soc = st.slider(
            t("initial_soc"),
            min_value=0,
            max_value=100,
            value=50,
            key="optimization_initial_soc"
        )

    with col2:

        degradation_cost = st.number_input(
            t("degradation_cost_unit"),
            min_value=0.0,
            max_value=100.0,
            value=5.0,
            step=1.0,
            key="optimization_degradation_cost"
        )

        discharging_power = st.number_input(
            t("max_discharging_power"),
            min_value=1.0,
            max_value=500.0,
            value=25.0,
            step=5.0,
            key="optimization_discharging_power"
        )

        discharging_efficiency = st.slider(
            t("discharging_efficiency"),
            min_value=50,
            max_value=100,
            value=95,
            key="optimization_discharging_efficiency"
        )

        final_soc = st.slider(
            t("final_soc"),
            min_value=0,
            max_value=100,
            value=50,
            key="optimization_final_soc"
        )

    submitted = st.form_submit_button(
        t("run_optimization"),
        type="primary",
        width="stretch"
    )


# Run optimization
if submitted:

    # Clear previous results
    st.session_state.pop(
        "battery_optimization_results",
        None
    )

    # Construct battery parameters
    battery_params = {
        "energy_capacity": capacity,
        "min_energy": 0.0,
        "max_charging_power": charging_power,
        "max_discharging_power": discharging_power,
        "charging_efficiency": charging_efficiency / 100,
        "discharging_efficiency": discharging_efficiency / 100,
        "initial_energy": capacity * initial_soc / 100,
        "final_energy": capacity * final_soc / 100,
        "degradation_cost": degradation_cost,
        "delta_t": 1.0
    }

    # Extract selected delivery day
    daily_df = predictions_df.loc[
        predictions_df.index.date == selected_date
    ].copy()

    if daily_df.empty:

        st.error(t("no_price_data"))
        st.stop()

    predicted_prices = daily_df[
        selected_model
    ].to_numpy()

    actual_prices = daily_df[
        "Actual"
    ].to_numpy()

    try:

        with st.spinner(t("solving_optimization")):

            # Forecast-based optimization
            results, summary = optimize_battery(
                predicted_prices,
                battery_params
            )

            # Perfect foresight optimization
            _, pf_summary = optimize_battery(
                actual_prices,
                battery_params
            )

            results.index = daily_df.index

            results["actual_price"] = actual_prices

            # Calculate realized economic performance
            dt = battery_params["delta_t"]

            results["actual_sales_revenue"] = (
                results["actual_price"]
                * results["discharging_power"]
                * dt
            )

            results["actual_purchase_cost"] = (
                results["actual_price"]
                * results["charging_power"]
                * dt
            )

            results["realized_profit"] = (
                results["actual_sales_revenue"]
                - results["actual_purchase_cost"]
                - results["degradation_cost"]
            )

            predicted_profit = (
                summary["total_predicted_profit"]
            )

            realized_profit = (
                results["realized_profit"].sum()
            )

            perfect_foresight_profit = (
                pf_summary["total_predicted_profit"]
            )

            opportunity_loss = (
                perfect_foresight_profit
                - realized_profit
            )

            profit_capture_ratio = (
                realized_profit
                / perfect_foresight_profit * 100
                if perfect_foresight_profit > 1e-6
                else np.nan
            )

            # Verify economic consistency
            if realized_profit > perfect_foresight_profit + 1e-5:

                raise RuntimeError(
                    t("economic_consistency_error")
                )

            # Store results across Streamlit reruns
            st.session_state[
                "battery_optimization_results"
            ] = {
                "results": results,
                "summary": summary,
                "battery_params": battery_params,
                "selected_model": selected_model,
                "selected_date": selected_date,
                "predicted_profit": predicted_profit,
                "realized_profit": realized_profit,
                "perfect_foresight_profit": perfect_foresight_profit,
                "opportunity_loss": opportunity_loss,
                "profit_capture_ratio": profit_capture_ratio
            }

    except Exception as error:

        st.error(f"{t('optimization_failed')}: {error}")


# Display optimization results
if "battery_optimization_results" in st.session_state:

    output = st.session_state[
        "battery_optimization_results"
    ]

    results = output["results"]
    summary = output["summary"]
    params = output["battery_params"]

    st.divider()

    st.subheader(t("optimization_results"))

    st.caption(
        f"{t('forecasting_model')}: {translate_model(output['selected_model'])} | "
        f"{t('delivery_date')}: {output['selected_date']} | "
        f"{t('number_of_periods')}: {len(results)}"
    )

    st.success(t("optimization_success"))

    # Economic performance indicators
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        t("predicted_profit"),
        f"€{output['predicted_profit']:,.2f}"
    )

    col2.metric(
        t("realized_profit"),
        f"€{output['realized_profit']:,.2f}"
    )

    col3.metric(
        t("perfect_foresight"),
        f"€{output['perfect_foresight_profit']:,.2f}"
    )

    ratio = output["profit_capture_ratio"]

    col4.metric(
        t("profit_capture_ratio"),
        f"{ratio:.2f}%" if np.isfinite(ratio) else t("not_available")
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        t("opportunity_loss"),
        f"€{output['opportunity_loss']:,.2f}"
    )

    col2.metric(
        t("charged_energy"),
        f"{summary['total_charged_energy']:.2f} MWh"
    )

    col3.metric(
        t("discharged_energy"),
        f"{summary['total_discharged_energy']:.2f} MWh"
    )

    col4.metric(
        t("solving_time"),
        f"{summary['solving_time']:.4f} s"
    )

    st.caption(
        t("realized_profit_caption")
    )

    st.divider()


    # Dispatch visualization
    st.subheader(t("optimal_battery_dispatch"))

    fig = make_subplots(
        rows=3,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.09,
        subplot_titles=[
            t("electricity_prices"),
            t("optimal_charging_discharging"),
            t("battery_stored_energy")
        ]
    )

    # Actual electricity prices
    fig.add_trace(
        go.Scatter(
            x=results.index,
            y=results["actual_price"],
            name=t("actual_price_trace"),
            line=dict(
                color="#111827",
                width=2.5
            )
        ),
        row=1,
        col=1
    )

    # Predicted electricity prices
    fig.add_trace(
        go.Scatter(
            x=results.index,
            y=results["predicted_price"],
            name=t("predicted_price"),
            line=dict(
                color="#2563EB",
                width=2,
                dash="dash"
            )
        ),
        row=1,
        col=1
    )

    # Charging power
    fig.add_trace(
        go.Bar(
            x=results.index,
            y=-results["charging_power"],
            name=t("charging"),
            marker_color="#2563EB"
        ),
        row=2,
        col=1
    )

    # Discharging power
    fig.add_trace(
        go.Bar(
            x=results.index,
            y=results["discharging_power"],
            name=t("discharging"),
            marker_color="#16A34A"
        ),
        row=2,
        col=1
    )

    # Stored energy profile
    energy_time = results.index.append(
        pd.DatetimeIndex([
            results.index[-1]
            + pd.Timedelta(hours=params["delta_t"])
        ])
    )

    energy_profile = np.concatenate([
        [params["initial_energy"]],
        results["stored_energy"].to_numpy()
    ])

    fig.add_trace(
        go.Scatter(
            x=energy_time,
            y=energy_profile,
            name=t("stored_energy"),
            mode="lines+markers",
            line=dict(
                color="#F59E0B",
                width=2.5
            )
        ),
        row=3,
        col=1
    )

    # Energy capacity limits
    fig.add_hline(
        y=params["energy_capacity"],
        line_dash="dash",
        line_color="gray",
        row=3,
        col=1
    )

    fig.add_hline(
        y=params["min_energy"],
        line_dash="dash",
        line_color="gray",
        row=3,
        col=1
    )

    fig.update_yaxes(
        title_text=t("price_axis"),
        row=1,
        col=1
    )

    fig.update_yaxes(
        title_text=t("power_axis"),
        row=2,
        col=1
    )

    fig.update_yaxes(
        title_text=t("energy_axis"),
        row=3,
        col=1
    )

    fig.update_xaxes(
        title_text=t("delivery_time"),
        row=3,
        col=1
    )

    fig.update_layout(
        height=850,
        barmode="relative",
        hovermode="x unified",
        legend_title_text=""
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.divider()


    # Profit comparison
    st.subheader(t("trading_profit_comparison"))

    fig = go.Figure(
        go.Bar(
            x=[
                t("predicted_profit"),
                t("realized_profit"),
                t("perfect_foresight")
            ],
            y=[
                output["predicted_profit"],
                output["realized_profit"],
                output["perfect_foresight_profit"]
            ],
            marker_color=[
                "#2563EB",
                "#16A34A",
                "#94A3B8"
            ],
            texttemplate="€%{y:,.2f}",
            textposition="outside",
            cliponaxis=False
        )
    )

    fig.update_layout(
        height=400,
        yaxis_title=t("net_profit_eur"),
        margin=dict(t=40)
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.divider()


    # Detailed dispatch results
    st.subheader(t("hourly_dispatch_results"))

    display_df = results[
        [
            "predicted_price",
            "actual_price",
            "charging_power",
            "discharging_power",
            "stored_energy",
            "degradation_cost",
            "predicted_profit",
            "realized_profit"
        ]
    ].copy()

    display_df.index.name = t("delivery_time")

    st.dataframe(
        display_df.round(2),
        width="stretch",
        column_config={
            "predicted_price": t("predicted_price_unit"),
            "actual_price": t("actual_price_unit"),
            "charging_power": t("charging_power_unit"),
            "discharging_power": t("discharging_power_unit"),
            "stored_energy": t("stored_energy_unit"),
            "degradation_cost": t("degradation_cost_eur"),
            "predicted_profit": t("predicted_profit_eur"),
            "realized_profit": t("realized_profit_eur"),
        }
    )

    st.download_button(
        label=t("download_optimization_results"),
        data=results.to_csv().encode("utf-8"),
        file_name=(
            f"battery_dispatch_{output['selected_date']}.csv"
        ),
        mime="text/csv"
    )

    st.divider()


    # Optimization statistics
    with st.expander(t("optimization_statistics")):

        col1, col2, col3 = st.columns(3)

        col1.metric(
            t("decision_variables"),
            summary["num_variables"]
        )

        col2.metric(
            t("constraints"),
            summary["num_constraints"]
        )

        col3.metric(
            t("final_energy"),
            f"{summary['final_energy']:.2f} MWh"
        )

        st.json(params)

else:

    st.info(
        t("optimization_initial_message")
    )


# Mathematical formulation
st.divider()

st.subheader(t("optimization_methodology"))

with st.expander(t("mathematical_formulation")):

    st.markdown(
        t("milp_description")
    )

    st.markdown(f"**{t('objective_function')}**")

    st.latex(
        r"""
        \max \sum_{t=1}^{T}
        \left[
        \hat{\lambda}_t(P_t^{dis}-P_t^{ch})
        -c_{deg}(P_t^{ch}+P_t^{dis})
        \right]\Delta t
        """
    )

    st.markdown(f"**{t('energy_balance')}**")

    st.latex(
        r"""
        E_t = E_0 +
        \sum_{i=1}^{t}
        \left(
        \eta_{ch}P_i^{ch}
        -\frac{P_i^{dis}}{\eta_{dis}}
        \right)\Delta t
        """
    )

    st.markdown(f"**{t('operational_constraints')}**")

    st.latex(
        r"E_{\min} \leq E_t \leq E_{\max}"
    )

    st.latex(
        r"0 \leq P_t^{ch} \leq u_t P_{\max}^{ch}"
    )

    st.latex(
        r"0 \leq P_t^{dis} \leq (1-u_t)P_{\max}^{dis}"
    )

    st.latex(
        r"u_t \in \{0,1\}"
    )

    st.latex(
        r"E_T = E_{\mathrm{final}}"
    )

    st.markdown(
        t("solver_description")
    )