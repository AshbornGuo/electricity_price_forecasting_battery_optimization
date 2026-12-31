"""
Trading Backtesting Dashboard

This module presents historical battery trading performance,
including annual profits, cumulative profits, monthly
comparisons, daily trading results, and detailed backtesting
records for the independent 2025 test period.
"""

from pathlib import Path
from datetime import date

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from dashboard.translations import t, translate_model


# Project paths
ROOT = Path(__file__).resolve().parents[1]

RESULT_DIR = ROOT / "results/battery_backtesting"

DAILY_PATH = RESULT_DIR / "annual/daily_profit.csv"

ANNUAL_PATH = RESULT_DIR / "analysis/annual_performance.csv"


# Load backtesting results
@st.cache_data
def load_backtesting_data():

    daily_df = pd.read_csv(DAILY_PATH)

    annual_df = pd.read_csv(ANNUAL_PATH)

    daily_df["Date"] = pd.to_datetime(
        daily_df["Date"]
    )

    daily_df = daily_df.sort_values(
        ["Model", "Date"]
    ).reset_index(drop=True)

    return daily_df, annual_df


daily_df, annual_df = load_backtesting_data()

models = annual_df["Model"].tolist()


# Consistent model colors
MODEL_COLORS = {
    "Perfect Foresight": "#64748B",
    "SARIMAX": "#16A34A",
    "SARIMA": "#F59E0B",
    "Random Forest": "#2563EB",
    "XGBoost": "#DC2626",
    "LightGBM": "#0891B2",
    "Linear Regression": "#9333EA",
    "Daily Naive": "#78716C",
    "Weekly Naive": "#EC4899"
}


# Page title
st.title(t('bt_trading_backtesting'))

st.caption(
    t('bt_netherlands_day_ahead_market_january_december_2025')
)

st.markdown(
    t('bt_76')
)

st.divider()


# Backtesting configuration
st.subheader(t('bt_backtesting_configuration'))

col1, col2, col3, col4 = st.columns(4)

col1.metric(t('bt_trading_days'), "365")

col2.metric(t('bt_battery_capacity'), "100 MWh")

col3.metric(t('bt_maximum_power'), "25 MW")

col4.metric(t('bt_optimization_runs'), "3,285")

with st.expander(t('bt_battery_parameters_and_assumptions')):

    config_df = pd.DataFrame({
        t("bt_parameter"): [
            t('bt_energy_capacity'),
            t('bt_minimum_energy'),
            t('bt_maximum_charging_power'),
            t('bt_maximum_discharging_power'),
            t('bt_charging_efficiency'),
            t('bt_discharging_efficiency'),
            t('bt_initial_energy'),
            t('bt_terminal_energy'),
            t('bt_degradation_cost'),
            t('bt_time_resolution')
        ],
        t("bt_value"): [
            "100 MWh",
            "0 MWh",
            "25 MW",
            "25 MW",
            "95%",
            "95%",
            "50 MWh",
            "50 MWh",
            t('bt_5_eur_mwh'),
            t('bt_1_hour')
        ]
    })

    st.dataframe(
        config_df,
        hide_index=True,
        width="stretch"
    )

    st.markdown(
        t('bt_77')
    )

st.divider()


# Annual trading summary
st.subheader(t('bt_annual_trading_summary'))

selected_model = st.selectbox(
    t('bt_select_forecasting_method'),
    options=models,
    index=models.index("SARIMAX"),
    format_func=translate_model,
    key="bt_annual_model"
)

selected_result = annual_df.loc[
    annual_df["Model"] == selected_model
].iloc[0]

baseline_profit = annual_df.loc[
    annual_df["Model"] == "Daily Naive",
    "Annual_Net_Profit"
].iloc[0]

profit_improvement = (
    selected_result["Annual_Net_Profit"]
    / baseline_profit - 1
) * 100

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    t('bt_annual_net_profit'),
    f"€{selected_result['Annual_Net_Profit']:,.2f}",
    f"{profit_improvement:+.2f}% {t('vs_daily_naive')}"
)

col2.metric(
    t('bt_average_daily_profit'),
    f"€{selected_result['Average_Daily_Profit']:,.2f}"
)

col3.metric(
    t('bt_profit_capture_ratio'),
    f"{selected_result['Profit_Capture_Ratio']:.2f}%"
)

col4.metric(
    t('bt_profitable_days_ratio'),
    f"{selected_result['Profitable_Days_Ratio']:.2f}%"
)

st.caption(
    t('bt_perfect_foresight_is_a_theoretical_benchmark_rather_than_a_deployable_forecasting_strategy')
)

st.divider()


# Model selection for comparative analysis
st.subheader(t('bt_trading_performance_comparison'))

selected_models = st.multiselect(
    t('bt_select_models_for_comparison'),
    options=models,
    default=[
        "Perfect Foresight",
        "SARIMAX",
        "LightGBM",
        "Random Forest",
        "Daily Naive"
    ],
    format_func=translate_model,
    key="bt_comparison_models"
)

if not selected_models:

    st.info(t('bt_please_select_at_least_one_model'))

    st.stop()


comparison_df = daily_df.loc[
    daily_df["Model"].isin(selected_models)
].copy()


# Cumulative trading profit
st.markdown(t('bt_cumulative_trading_profit'))

comparison_df["Cumulative_Profit"] = (
    comparison_df.groupby("Model")[
        "Realized_Profit"
    ].cumsum()
)

comparison_df["Model_Display"] = comparison_df["Model"].apply(translate_model)

fig = px.line(
    comparison_df,
    x="Date",
    y="Cumulative_Profit",
    color="Model_Display",
    color_discrete_map={translate_model(k): v for k, v in MODEL_COLORS.items()},
    labels={
        "Date": t('bt_delivery_date'),
        "Cumulative_Profit": t('bt_cumulative_net_profit_eur'),
        "Model_Display": t('bt_forecasting_method')
    }
)

fig.update_layout(
    height=500,
    hovermode="x unified",
    legend_title_text=""
)

fig.update_yaxes(
    tickprefix="€",
    separatethousands=True
)

st.plotly_chart(
    fig,
    width="stretch"
)

st.caption(
    t('bt_cumulative_profit_is_calculated_by_summing_daily_realized_net_trading_profits')
)


# Annual trading profit comparison
st.markdown(t('bt_annual_trading_profit'))

annual_comparison = annual_df.loc[
    annual_df["Model"].isin(selected_models)
].sort_values(
    "Annual_Net_Profit",
    ascending=True
).copy()

annual_comparison["Profit_Million"] = (
    annual_comparison["Annual_Net_Profit"] / 1e6
)

annual_comparison["Model_Display"] = annual_comparison["Model"].apply(translate_model)

fig = px.bar(
    annual_comparison,
    x="Profit_Million",
    y="Model_Display",
    color="Model_Display",
    orientation="h",
    text="Profit_Million",
    color_discrete_map={translate_model(k): v for k, v in MODEL_COLORS.items()},
    labels={
        "Profit_Million": t('bt_annual_net_profit_million_eur'),
        "Model_Display": t('bt_forecasting_method')
    }
)

fig.update_traces(
    texttemplate="€%{text:.3f}M",
    textposition="outside",
    cliponaxis=False
)

fig.update_layout(
    height=400,
    showlegend=False,
    margin=dict(l=20, r=80, t=30, b=20)
)

fig.update_yaxes(
    categoryorder="array",
    categoryarray=annual_comparison["Model_Display"].tolist()
)

st.plotly_chart(
    fig,
    width="stretch"
)

st.divider()


# Monthly trading performance
st.subheader(t('bt_monthly_trading_performance'))

comparison_df["Month"] = (
    comparison_df["Date"]
    .dt.to_period("M")
    .astype(str)
)

monthly_df = (
    comparison_df.groupby(
        ["Month", "Model"],
        as_index=False
    )["Realized_Profit"].sum()
)

monthly_df["Model_Display"] = monthly_df["Model"].apply(translate_model)

fig = px.bar(
    monthly_df,
    x="Month",
    y="Realized_Profit",
    color="Model_Display",
    barmode="group",
    color_discrete_map={translate_model(k): v for k, v in MODEL_COLORS.items()},
    labels={
        "Month": t('bt_delivery_month'),
        "Realized_Profit": t('bt_monthly_net_profit_eur'),
        "Model_Display": t('bt_forecasting_method')
    }
)

fig.update_layout(
    height=500,
    hovermode="x unified",
    legend_title_text=""
)

fig.update_yaxes(
    tickprefix="€",
    separatethousands=True
)

st.plotly_chart(
    fig,
    width="stretch"
)


# Monthly profit table
with st.expander(t('bt_monthly_trading_profit_table')):

    monthly_table = monthly_df.pivot(
        index="Month",
        columns="Model",
        values="Realized_Profit"
    )

    st.dataframe(
        monthly_table.rename(columns=translate_model).rename_axis(t("bt_month")).round(2),
        width="stretch"
    )

st.divider()


# Daily trading performance
st.subheader(t('bt_daily_trading_performance'))

col1, col2 = st.columns(2)

with col1:

    daily_model = st.selectbox(
        t('bt_select_model_for_daily_analysis'),
        options=models,
        index=models.index("SARIMAX"),
        format_func=translate_model,
        key="bt_daily_model"
    )

with col2:

    selected_dates = st.date_input(
        t('bt_trading_date_range'),
        value=(
            date(2025, 1, 1),
            date(2025, 1, 31)
        ),
        min_value=date(2025, 1, 1),
        max_value=date(2025, 12, 31),
        key="bt_dates"
    )


if len(selected_dates) == 2:

    start_date, end_date = selected_dates

    filtered_df = daily_df.loc[
        (daily_df["Model"] == daily_model)
        & (daily_df["Date"].dt.date >= start_date)
        & (daily_df["Date"].dt.date <= end_date)
    ].copy()

    if filtered_df.empty:

        st.warning(
            t('bt_no_trading_results_available_for_this_period')
        )

    else:

        # Selected period performance
        period_profit = filtered_df[
            "Realized_Profit"
        ].sum()

        period_pf_profit = filtered_df[
            "Perfect_Foresight_Profit"
        ].sum()

        profitable_days = (
            filtered_df["Realized_Profit"] > 0
        ).sum()

        loss_making_days = (
            filtered_df["Realized_Profit"] < 0
        ).sum()

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            t('bt_period_net_profit'),
            f"€{period_profit:,.2f}"
        )

        col2.metric(
            t('bt_perfect_foresight_profit'),
            f"€{period_pf_profit:,.2f}"
        )

        col3.metric(
            t('bt_profitable_days'),
            int(profitable_days)
        )

        col4.metric(
            t('bt_loss_making_days'),
            int(loss_making_days)
        )


        # Daily profit comparison
        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                x=filtered_df["Date"],
                y=filtered_df["Predicted_Profit"],
                name=t('bt_predicted_profit'),
                marker_color="#2563EB"
            )
        )

        fig.add_trace(
            go.Bar(
                x=filtered_df["Date"],
                y=filtered_df["Realized_Profit"],
                name=t('bt_realized_profit'),
                marker_color="#16A34A"
            )
        )

        fig.add_trace(
            go.Scatter(
                x=filtered_df["Date"],
                y=filtered_df["Perfect_Foresight_Profit"],
                name=translate_model("Perfect Foresight"),
                mode="lines+markers",
                line=dict(
                    color="#64748B",
                    dash="dash",
                    width=2
                )
            )
        )

        fig.add_hline(
            y=0,
            line_color="gray",
            line_dash="dash"
        )

        fig.update_layout(
            height=500,
            barmode="group",
            xaxis_title=t('bt_delivery_date'),
            yaxis_title=t('bt_daily_net_profit_eur'),
            hovermode="x unified",
            legend_title_text=""
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )


        # Daily trading profit distribution
        st.markdown(t('bt_daily_realized_profit'))

        filtered_df["Trading_Result"] = (
            filtered_df["Realized_Profit"].apply(
                lambda value: (
                    t('bt_profitable') if value > 0
                    else t('bt_loss_making') if value < 0
                    else t('bt_break_even')
                )
            )
        )

        fig = px.bar(
            filtered_df,
            x="Date",
            y="Realized_Profit",
            color="Trading_Result",
            color_discrete_map={
                t('bt_profitable'): "#16A34A",
                t('bt_loss_making'): "#DC2626",
                t('bt_break_even'): "#94A3B8"
            },
            labels={
                "Date": t('bt_delivery_date'),
                "Realized_Profit": t('bt_realized_net_profit_eur'),
                "Trading_Result": t('bt_trading_result')
            }
        )

        fig.update_layout(
            height=400,
            legend_title_text="",
            hovermode="x unified"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

        st.divider()


        # Detailed backtesting records
        st.subheader(t('bt_detailed_backtesting_results'))

        display_columns = [
            "Date",
            "Model",
            "Predicted_Profit",
            "Realized_Profit",
            "Perfect_Foresight_Profit",
            "Opportunity_Loss",
            "Profit_Capture_Ratio",
            "Charged_Energy",
            "Discharged_Energy",
            "Degradation_Cost",
            "Solving_Time_Seconds"
        ]

        display_df = filtered_df[
            display_columns
        ].copy()

        display_df["Date"] = (
            display_df["Date"].dt.strftime("%Y-%m-%d")
        )

        st.dataframe(
            display_df.assign(Model=display_df["Model"].apply(translate_model)).round(2),
            column_config={'Date': t('bt_delivery_date'), 'Model': t('bt_model'), 'Predicted_Profit': t('bt_predicted_profit'), 'Realized_Profit': t('bt_realized_profit'), 'Perfect_Foresight_Profit': t('bt_perfect_foresight_profit'), 'Opportunity_Loss': t('bt_opportunity_loss'), 'Profit_Capture_Ratio': t('bt_profit_capture_ratio'), 'Charged_Energy': t('bt_charged_energy_mwh'), 'Discharged_Energy': t('bt_discharged_energy_mwh'), 'Degradation_Cost': t('bt_degradation_cost_eur'), 'Solving_Time_Seconds': t('bt_solving_time_s')},
            hide_index=True,
            width="stretch"
        )

        st.download_button(
            label=t('bt_download_selected_backtesting_results'),
            data=display_df.to_csv(
                index=False
            ).encode("utf-8"),
            file_name=(
                f"backtesting_{daily_model}_"
                f"{start_date}_{end_date}.csv"
            ),
            mime="text/csv"
        )

else:

    st.info(t('bt_please_select_a_complete_date_range'))


st.divider()


# Backtesting methodology
st.subheader(t('bt_backtesting_methodology'))

with st.expander(t('bt_daily_trading_simulation')):

    st.markdown(
        t('bt_78')
    )

with st.expander(t('bt_economic_evaluation')):

    st.markdown(t('bt_realized_net_profit'))

    st.latex(
        r"""
        \Pi^{realized}
        =
        \sum_{t=1}^{T}
        \left[
        \lambda_t^{actual}
        (P_t^{dis}-P_t^{ch})
        -
        c_{deg}(P_t^{ch}+P_t^{dis})
        \right]\Delta t
        """
    )

    st.markdown(t('bt_opportunity_loss'))

    st.latex(
        r"""
        L^{opportunity}
        =
        \Pi^{PF}-\Pi^{realized}
        """
    )

    st.markdown(t('bt_annual_profit_capture_ratio'))

    st.latex(
        r"""
        PCR =
        \frac{
        \sum_{d=1}^{365}\Pi_d^{realized}
        }{
        \sum_{d=1}^{365}\Pi_d^{PF}
        }
        \times 100\%
        """
    )

with st.expander(t('bt_backtesting_assumptions_and_limitations')):

    st.markdown(
        t('bt_79')
    )