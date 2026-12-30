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
st.title("Trading Backtesting")

st.caption(
    "Netherlands | Day-ahead Market | January–December 2025"
)

st.markdown(
    """
    Explore historical battery arbitrage performance
    across different electricity price forecasting methods.

    Daily dispatch decisions are optimized using predicted
    electricity prices and evaluated using actual market
    prices.
    """
)

st.divider()


# Backtesting configuration
st.subheader("Backtesting Configuration")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Trading Days", "365")

col2.metric("Battery Capacity", "100 MWh")

col3.metric("Maximum Power", "25 MW")

col4.metric("Optimization Runs", "3,285")

with st.expander("Battery Parameters and Assumptions"):

    config_df = pd.DataFrame({
        "Parameter": [
            "Energy Capacity",
            "Minimum Energy",
            "Maximum Charging Power",
            "Maximum Discharging Power",
            "Charging Efficiency",
            "Discharging Efficiency",
            "Initial Energy",
            "Terminal Energy",
            "Degradation Cost",
            "Time Resolution"
        ],
        "Value": [
            "100 MWh",
            "0 MWh",
            "25 MW",
            "25 MW",
            "95%",
            "95%",
            "50 MWh",
            "50 MWh",
            "5 EUR/MWh",
            "1 hour"
        ]
    })

    st.dataframe(
        config_df,
        hide_index=True,
        use_container_width=True
    )

    st.markdown(
        """
        Each delivery day is optimized independently,
        with identical initial and terminal energy levels.

        All forecasting methods use the same battery
        configuration and optimization constraints.
        """
    )

st.divider()


# Annual trading summary
st.subheader("Annual Trading Summary")

selected_model = st.selectbox(
    "Select Forecasting Method",
    options=models,
    index=models.index("SARIMAX")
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
    "Annual Net Profit",
    f"€{selected_result['Annual_Net_Profit']:,.2f}",
    f"{profit_improvement:+.2f}% vs Daily Naive"
)

col2.metric(
    "Average Daily Profit",
    f"€{selected_result['Average_Daily_Profit']:,.2f}"
)

col3.metric(
    "Profit Capture Ratio",
    f"{selected_result['Profit_Capture_Ratio']:.2f}%"
)

col4.metric(
    "Profitable Days",
    f"{selected_result['Profitable_Days_Ratio']:.2f}%"
)

st.caption(
    "Perfect Foresight is a theoretical benchmark "
    "rather than a deployable forecasting strategy."
)

st.divider()


# Model selection for comparative analysis
st.subheader("Trading Performance Comparison")

selected_models = st.multiselect(
    "Select Models for Comparison",
    options=models,
    default=[
        "Perfect Foresight",
        "SARIMAX",
        "LightGBM",
        "Random Forest",
        "Daily Naive"
    ]
)

if not selected_models:

    st.info("Please select at least one model.")

    st.stop()


comparison_df = daily_df.loc[
    daily_df["Model"].isin(selected_models)
].copy()


# Cumulative trading profit
st.markdown("#### Cumulative Trading Profit")

comparison_df["Cumulative_Profit"] = (
    comparison_df.groupby("Model")[
        "Realized_Profit"
    ].cumsum()
)

fig = px.line(
    comparison_df,
    x="Date",
    y="Cumulative_Profit",
    color="Model",
    color_discrete_map=MODEL_COLORS,
    labels={
        "Date": "Delivery Date",
        "Cumulative_Profit": "Cumulative Net Profit (EUR)",
        "Model": "Forecasting Method"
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
    use_container_width=True
)

st.caption(
    "Cumulative profit is calculated by summing "
    "daily realized net trading profits."
)


# Annual trading profit comparison
st.markdown("#### Annual Trading Profit")

annual_comparison = annual_df.loc[
    annual_df["Model"].isin(selected_models)
].sort_values(
    "Annual_Net_Profit",
    ascending=True
).copy()

annual_comparison["Profit_Million"] = (
    annual_comparison["Annual_Net_Profit"] / 1e6
)

fig = px.bar(
    annual_comparison,
    x="Profit_Million",
    y="Model",
    color="Model",
    orientation="h",
    text="Profit_Million",
    color_discrete_map=MODEL_COLORS,
    labels={
        "Profit_Million": "Annual Net Profit (Million EUR)",
        "Model": "Forecasting Method"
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
    categoryarray=annual_comparison["Model"].tolist()
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()


# Monthly trading performance
st.subheader("Monthly Trading Performance")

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

fig = px.bar(
    monthly_df,
    x="Month",
    y="Realized_Profit",
    color="Model",
    barmode="group",
    color_discrete_map=MODEL_COLORS,
    labels={
        "Month": "Delivery Month",
        "Realized_Profit": "Monthly Net Profit (EUR)",
        "Model": "Forecasting Method"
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
    use_container_width=True
)


# Monthly profit table
with st.expander("Monthly Trading Profit Table"):

    monthly_table = monthly_df.pivot(
        index="Month",
        columns="Model",
        values="Realized_Profit"
    )

    st.dataframe(
        monthly_table.round(2),
        use_container_width=True
    )

st.divider()


# Daily trading performance
st.subheader("Daily Trading Performance")

col1, col2 = st.columns(2)

with col1:

    daily_model = st.selectbox(
        "Select Model for Daily Analysis",
        options=models,
        index=models.index("SARIMAX")
    )

with col2:

    selected_dates = st.date_input(
        "Trading Date Range",
        value=(
            date(2025, 1, 1),
            date(2025, 1, 31)
        ),
        min_value=date(2025, 1, 1),
        max_value=date(2025, 12, 31)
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
            "No trading results available for this period."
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
            "Period Net Profit",
            f"€{period_profit:,.2f}"
        )

        col2.metric(
            "Perfect Foresight Profit",
            f"€{period_pf_profit:,.2f}"
        )

        col3.metric(
            "Profitable Days",
            int(profitable_days)
        )

        col4.metric(
            "Loss-making Days",
            int(loss_making_days)
        )


        # Daily profit comparison
        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                x=filtered_df["Date"],
                y=filtered_df["Predicted_Profit"],
                name="Predicted Profit",
                marker_color="#2563EB"
            )
        )

        fig.add_trace(
            go.Bar(
                x=filtered_df["Date"],
                y=filtered_df["Realized_Profit"],
                name="Realized Profit",
                marker_color="#16A34A"
            )
        )

        fig.add_trace(
            go.Scatter(
                x=filtered_df["Date"],
                y=filtered_df["Perfect_Foresight_Profit"],
                name="Perfect Foresight",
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
            xaxis_title="Delivery Date",
            yaxis_title="Daily Net Profit (EUR)",
            hovermode="x unified",
            legend_title_text=""
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


        # Daily trading profit distribution
        st.markdown("#### Daily Realized Profit")

        filtered_df["Trading_Result"] = (
            filtered_df["Realized_Profit"].apply(
                lambda value: (
                    "Profitable" if value > 0
                    else "Loss-making" if value < 0
                    else "Break-even"
                )
            )
        )

        fig = px.bar(
            filtered_df,
            x="Date",
            y="Realized_Profit",
            color="Trading_Result",
            color_discrete_map={
                "Profitable": "#16A34A",
                "Loss-making": "#DC2626",
                "Break-even": "#94A3B8"
            },
            labels={
                "Date": "Delivery Date",
                "Realized_Profit": "Realized Net Profit (EUR)",
                "Trading_Result": "Trading Result"
            }
        )

        fig.update_layout(
            height=400,
            legend_title_text="",
            hovermode="x unified"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.divider()


        # Detailed backtesting records
        st.subheader("Detailed Backtesting Results")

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
            display_df.round(2),
            hide_index=True,
            use_container_width=True
        )

        st.download_button(
            label="Download Selected Backtesting Results",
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

    st.info("Please select a complete date range.")


st.divider()


# Backtesting methodology
st.subheader("Backtesting Methodology")

with st.expander("Daily Trading Simulation"):

    st.markdown(
        """
        1. Extract predicted electricity prices for each
           delivery day.

        2. Optimize battery charging and discharging
           schedules using the predicted prices.

        3. Keep the optimized dispatch decisions fixed.

        4. Calculate realized trading profits using
           actual electricity prices.

        5. Optimize the same battery model using actual
           prices to obtain the Perfect Foresight benchmark.

        6. Repeat the procedure for all delivery days
           and forecasting methods.
        """
    )

with st.expander("Economic Evaluation"):

    st.markdown("**Realized Net Profit**")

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

    st.markdown("**Opportunity Loss**")

    st.latex(
        r"""
        L^{opportunity}
        =
        \Pi^{PF}-\Pi^{realized}
        """
    )

    st.markdown("**Annual Profit Capture Ratio**")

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

with st.expander("Backtesting Assumptions and Limitations"):

    st.markdown(
        """
        - Historical simulation rather than live trading.
        - Fixed battery technical and economic parameters.
        - Independent daily optimization.
        - Identical initial and terminal energy levels.
        - Full execution at historical market prices.
        - No market impact or liquidity constraints.
        - No capital investment or financing costs.
        - No additional grid fees or market participation costs.
        - Hourly representation of electricity prices,
          including aggregated 15-minute prices in late 2025.
        - Perfect Foresight is a theoretical upper bound
          under the same operating constraints.
        """
    )