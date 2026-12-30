"""
Performance Analysis Dashboard

This module evaluates the economic performance and risk
of forecast-based battery trading strategies, including
profit capture ratios, opportunity losses, daily profit
distributions, maximum drawdowns, and risk-return trade-offs.
"""

from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


# Project paths
ROOT = Path(__file__).resolve().parents[1]

RESULT_DIR = ROOT / "results/battery_backtesting"

ANNUAL_PATH = RESULT_DIR / "analysis/annual_performance.csv"

DAILY_PATH = RESULT_DIR / "annual/daily_profit.csv"


# Load performance data
@st.cache_data
def load_performance_data():

    annual_df = pd.read_csv(ANNUAL_PATH)

    daily_df = pd.read_csv(DAILY_PATH)

    daily_df["Date"] = pd.to_datetime(
        daily_df["Date"]
    )

    daily_df = daily_df.sort_values(
        ["Model", "Date"]
    ).reset_index(drop=True)

    return annual_df, daily_df


annual_df, daily_df = load_performance_data()


# Exclude the theoretical benchmark
strategy_df = annual_df.loc[
    annual_df["Model"] != "Perfect Foresight"
].copy()

models = strategy_df["Model"].tolist()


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
st.title("Performance & Risk Analysis")

st.caption(
    "Economic Evaluation | Risk Analysis | 2025 Backtesting"
)

st.markdown(
    """
    Evaluate the economic performance, profitability,
    and risk characteristics of forecast-based battery
    trading strategies.

    Compare trading outcomes beyond forecasting accuracy
    and identify strategies that provide attractive
    risk-return trade-offs.
    """
)

st.divider()


# Key economic performance indicators
st.subheader("Key Performance Indicators")

best_profit = strategy_df.loc[
    strategy_df["Annual_Net_Profit"].idxmax()
]

best_capture = strategy_df.loc[
    strategy_df["Profit_Capture_Ratio"].idxmax()
]

lowest_drawdown = strategy_df.loc[
    strategy_df["Maximum_Drawdown"].idxmin()
]

best_profitable_days = strategy_df.loc[
    strategy_df["Profitable_Days_Ratio"].idxmax()
]

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Highest Annual Profit",
    f"€{best_profit['Annual_Net_Profit'] / 1e6:.2f}M"
)

col1.caption(best_profit["Model"])

col2.metric(
    "Highest Profit Capture",
    f"{best_capture['Profit_Capture_Ratio']:.2f}%"
)

col2.caption(best_capture["Model"])

col3.metric(
    "Lowest Maximum Drawdown",
    f"€{lowest_drawdown['Maximum_Drawdown']:,.2f}"
)

col3.caption(lowest_drawdown["Model"])

col4.metric(
    "Highest Profitable Days Ratio",
    f"{best_profitable_days['Profitable_Days_Ratio']:.2f}%"
)

col4.caption(best_profitable_days["Model"])

st.caption(
    "Perfect Foresight is excluded from the strategy rankings "
    "because it requires advance knowledge of actual prices."
)

st.divider()


# Model selection
selected_models = st.multiselect(
    "Select Forecasting Methods for Analysis",
    options=models,
    default=models
)

if not selected_models:

    st.info("Please select at least one forecasting method.")

    st.stop()


filtered_annual = strategy_df.loc[
    strategy_df["Model"].isin(selected_models)
].copy()

filtered_daily = daily_df.loc[
    daily_df["Model"].isin(selected_models)
].copy()


# Profit capture ratio
st.subheader("Profit Capture Ratio")

st.markdown(
    """
    The profit capture ratio measures how much of the
    theoretical maximum trading profit is captured by
    each forecast-based strategy.
    """
)

capture_df = filtered_annual.sort_values(
    "Profit_Capture_Ratio"
)

fig = px.bar(
    capture_df,
    x="Profit_Capture_Ratio",
    y="Model",
    orientation="h",
    color="Model",
    text="Profit_Capture_Ratio",
    color_discrete_map=MODEL_COLORS,
    labels={
        "Profit_Capture_Ratio": "Profit Capture Ratio (%)",
        "Model": "Forecasting Method"
    }
)

fig.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside",
    cliponaxis=False
)

fig.add_vline(
    x=100,
    line_dash="dash",
    line_color="gray",
    annotation_text="Perfect Foresight"
)

fig.update_layout(
    height=420,
    showlegend=False,
    margin=dict(l=20, r=80, t=40, b=20)
)

fig.update_xaxes(
    range=[0, 110]
)

fig.update_yaxes(
    categoryorder="array",
    categoryarray=capture_df["Model"].tolist()
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()


# Opportunity loss
st.subheader("Opportunity Loss")

st.markdown(
    """
    Opportunity loss represents the difference between
    the Perfect Foresight benchmark and the realized
    trading profit of a forecast-based strategy.

    Lower values indicate better economic performance.
    """
)

loss_df = filtered_annual.sort_values(
    "Opportunity_Loss",
    ascending=False
)

fig = px.bar(
    loss_df,
    x="Opportunity_Loss",
    y="Model",
    orientation="h",
    color="Model",
    text="Opportunity_Loss",
    color_discrete_map=MODEL_COLORS,
    labels={
        "Opportunity_Loss": "Annual Opportunity Loss (EUR)",
        "Model": "Forecasting Method"
    }
)

fig.update_traces(
    texttemplate="€%{text:,.0f}",
    textposition="outside",
    cliponaxis=False
)

fig.update_layout(
    height=420,
    showlegend=False,
    margin=dict(l=20, r=100, t=20, b=20)
)

fig.update_yaxes(
    categoryorder="array",
    categoryarray=loss_df["Model"].tolist()
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()


# Daily profit distribution
st.subheader("Daily Profit Distribution")

st.markdown(
    """
    Compare the distribution of daily realized profits,
    including median profits, variability, extreme
    observations, and loss-making days.
    """
)

fig = px.box(
    filtered_daily,
    x="Model",
    y="Realized_Profit",
    color="Model",
    color_discrete_map=MODEL_COLORS,
    points="outliers",
    labels={
        "Model": "Forecasting Method",
        "Realized_Profit": "Daily Realized Profit (EUR)"
    }
)

fig.add_hline(
    y=0,
    line_dash="dash",
    line_color="gray"
)

fig.update_layout(
    height=500,
    showlegend=False
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()


# Maximum drawdown analysis
st.subheader("Maximum Drawdown")

st.markdown(
    """
    Maximum drawdown measures the largest decline
    from a historical peak in cumulative trading profit.

    It provides an indication of downside risk during
    the backtesting period.
    """
)

drawdown_df = filtered_annual.sort_values(
    "Maximum_Drawdown",
    ascending=False
)

fig = px.bar(
    drawdown_df,
    x="Maximum_Drawdown",
    y="Model",
    orientation="h",
    color="Model",
    text="Maximum_Drawdown",
    color_discrete_map=MODEL_COLORS,
    labels={
        "Maximum_Drawdown": "Maximum Drawdown (EUR)",
        "Model": "Forecasting Method"
    }
)

fig.update_traces(
    texttemplate="€%{text:,.0f}",
    textposition="outside",
    cliponaxis=False
)

fig.update_layout(
    height=420,
    showlegend=False,
    margin=dict(l=20, r=90, t=20, b=20)
)

fig.update_yaxes(
    categoryorder="array",
    categoryarray=drawdown_df["Model"].tolist()
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# Drawdown over time
st.markdown("#### Drawdown over Time")

drawdown_daily = filtered_daily.copy()

drawdown_daily["Cumulative_Profit"] = (
    drawdown_daily.groupby("Model")[
        "Realized_Profit"
    ].cumsum()
)

drawdown_daily["Running_Peak"] = (
    drawdown_daily.groupby("Model")[
        "Cumulative_Profit"
    ].cummax().clip(lower=0)
)

drawdown_daily["Drawdown"] = (
    drawdown_daily["Cumulative_Profit"]
    - drawdown_daily["Running_Peak"]
)

fig = px.line(
    drawdown_daily,
    x="Date",
    y="Drawdown",
    color="Model",
    color_discrete_map=MODEL_COLORS,
    labels={
        "Date": "Delivery Date",
        "Drawdown": "Drawdown (EUR)",
        "Model": "Forecasting Method"
    }
)

fig.update_layout(
    height=450,
    hovermode="x unified",
    legend_title_text=""
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.caption(
    "Drawdown is measured in absolute EUR based on cumulative "
    "daily trading profit, not portfolio equity."
)

st.divider()


# Profitable days analysis
st.subheader("Trading Profitability")

profitability_df = filtered_annual[
    [
        "Model",
        "Profitable_Days",
        "Loss_Making_Days",
        "Zero_Profit_Days"
    ]
].melt(
    id_vars="Model",
    var_name="Trading_Result",
    value_name="Number_of_Days"
)

profitability_df["Trading_Result"] = (
    profitability_df["Trading_Result"].map({
        "Profitable_Days": "Profitable",
        "Loss_Making_Days": "Loss-making",
        "Zero_Profit_Days": "Break-even"
    })
)

fig = px.bar(
    profitability_df,
    x="Model",
    y="Number_of_Days",
    color="Trading_Result",
    barmode="stack",
    color_discrete_map={
        "Profitable": "#16A34A",
        "Loss-making": "#DC2626",
        "Break-even": "#94A3B8"
    },
    labels={
        "Model": "Forecasting Method",
        "Number_of_Days": "Number of Trading Days",
        "Trading_Result": "Trading Result"
    }
)

fig.update_layout(
    height=450,
    legend_title_text=""
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()


# Risk-return trade-off
st.subheader("Risk-Return Trade-off")

risk_metric = st.selectbox(
    "Select Risk Metric",
    options=[
        "Maximum_Drawdown",
        "Daily_Profit_Std"
    ],
    format_func=lambda value: {
        "Maximum_Drawdown": "Maximum Drawdown",
        "Daily_Profit_Std": "Daily Profit Standard Deviation"
    }[value]
)

risk_labels = {
    "Maximum_Drawdown": "Maximum Drawdown (EUR)",
    "Daily_Profit_Std": "Daily Profit Standard Deviation (EUR)"
}

risk_df = filtered_annual.copy()

risk_df["Annual_Profit_Million"] = (
    risk_df["Annual_Net_Profit"] / 1e6
)


# Identify non-dominated strategies
pareto_models = []

for _, candidate in risk_df.iterrows():

    dominated = (
        (risk_df[risk_metric] <= candidate[risk_metric])
        & (
            risk_df["Annual_Net_Profit"]
            >= candidate["Annual_Net_Profit"]
        )
        & (
            (risk_df[risk_metric] < candidate[risk_metric])
            | (
                risk_df["Annual_Net_Profit"]
                > candidate["Annual_Net_Profit"]
            )
        )
    ).any()

    if not dominated:

        pareto_models.append(candidate["Model"])


risk_df["Pareto_Status"] = risk_df["Model"].apply(
    lambda model: (
        "Non-dominated"
        if model in pareto_models
        else "Dominated"
    )
)

fig = px.scatter(
    risk_df,
    x=risk_metric,
    y="Annual_Profit_Million",
    color="Pareto_Status",
    text="Model",
    hover_data=[
        "Profit_Capture_Ratio",
        "Profitable_Days_Ratio"
    ],
    color_discrete_map={
        "Non-dominated": "#16A34A",
        "Dominated": "#94A3B8"
    },
    labels={
        risk_metric: risk_labels[risk_metric],
        "Annual_Profit_Million": "Annual Net Profit (Million EUR)",
        "Pareto_Status": "Strategy Status"
    }
)

fig.update_traces(
    marker=dict(size=13),
    textposition="top center"
)


# Plot the Pareto frontier
pareto_df = risk_df.loc[
    risk_df["Model"].isin(pareto_models)
].sort_values(risk_metric)

if len(pareto_df) > 1:

    fig.add_trace(
        go.Scatter(
            x=pareto_df[risk_metric],
            y=pareto_df["Annual_Profit_Million"],
            mode="lines",
            name="Pareto Frontier",
            line=dict(
                color="#16A34A",
                dash="dash",
                width=2
            )
        )
    )

fig.update_layout(
    height=550,
    legend_title_text="",
    margin=dict(t=60, r=60)
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.markdown(
    "**Non-dominated strategies:** "
    + ", ".join(pareto_models)
)

st.caption(
    "Non-dominated strategies are identified by maximizing "
    "annual profit and minimizing the selected risk metric "
    "among the currently selected forecasting methods."
)

st.divider()


# Overall performance comparison
st.subheader("Overall Performance Comparison")

display_columns = [
    "Model",
    "Annual_Net_Profit",
    "Average_Daily_Profit",
    "Daily_Profit_Std",
    "Profitable_Days_Ratio",
    "Maximum_Drawdown",
    "Profit_Capture_Ratio",
    "Opportunity_Loss"
]

display_df = filtered_annual[
    display_columns
].sort_values(
    "Annual_Net_Profit",
    ascending=False
)

st.dataframe(
    display_df,
    hide_index=True,
    use_container_width=True,
    column_config={
        "Annual_Net_Profit":
            st.column_config.NumberColumn(
                "Annual Net Profit (EUR)",
                format="%.2f"
            ),
        "Average_Daily_Profit":
            st.column_config.NumberColumn(
                "Average Daily Profit (EUR)",
                format="%.2f"
            ),
        "Daily_Profit_Std":
            st.column_config.NumberColumn(
                "Daily Profit Std (EUR)",
                format="%.2f"
            ),
        "Profitable_Days_Ratio":
            st.column_config.NumberColumn(
                "Profitable Days (%)",
                format="%.2f"
            ),
        "Maximum_Drawdown":
            st.column_config.NumberColumn(
                "Maximum Drawdown (EUR)",
                format="%.2f"
            ),
        "Profit_Capture_Ratio":
            st.column_config.NumberColumn(
                "Profit Capture (%)",
                format="%.2f"
            ),
        "Opportunity_Loss":
            st.column_config.NumberColumn(
                "Opportunity Loss (EUR)",
                format="%.2f"
            )
    }
)

st.download_button(
    label="Download Performance Results",
    data=display_df.to_csv(
        index=False
    ).encode("utf-8"),
    file_name="trading_performance_comparison.csv",
    mime="text/csv"
)

st.divider()


# Metric definitions
st.subheader("Performance Evaluation Methodology")

with st.expander("Profit Capture Ratio"):

    st.latex(
        r"""
        PCR =
        \frac{
        \sum_{d=1}^{D}\Pi_d^{realized}
        }{
        \sum_{d=1}^{D}\Pi_d^{PF}
        }
        \times 100\%
        """
    )

    st.markdown(
        """
        The percentage of theoretical maximum trading
        profit captured by a forecast-based strategy.
        """
    )

with st.expander("Opportunity Loss"):

    st.latex(
        r"""
        L =
        \sum_{d=1}^{D}\Pi_d^{PF}
        -
        \sum_{d=1}^{D}\Pi_d^{realized}
        """
    )

    st.markdown(
        """
        The difference between theoretical maximum profit
        and realized trading profit.
        """
    )

with st.expander("Maximum Drawdown"):

    st.latex(
        r"""
        C_t = \sum_{d=1}^{t}\Pi_d^{realized},
        \qquad C_0 = 0
        """
    )

    st.latex(
        r"""
        MDD =
        \max_{0 \leq t \leq D}
        \left(
        \max_{0 \leq s \leq t} C_s - C_t
        \right)
        """
    )

    st.markdown(
        """
        The largest peak-to-trough decline in cumulative
        daily trading profit, measured in absolute EUR.
        """
    )

with st.expander("Profitable Days Ratio"):

    st.latex(
        r"""
        PDR =
        \frac{
        \sum_{d=1}^{D}
        \mathbb{1}(\Pi_d^{realized}>0)
        }{D}
        \times 100\%
        """
    )

with st.expander("Risk-Return Pareto Analysis"):

    st.markdown(
        """
        A strategy is non-dominated if no other selected
        strategy provides both higher or equal annual
        profit and lower or equal risk, with at least
        one strict improvement.

        The Pareto frontier highlights strategies offering
        different trade-offs between profitability and risk.
        """
    )

with st.expander("Analysis Limitations"):

    st.markdown(
        """
        - Results are based on one historical test year.
        - Simulated profits are not actual investment returns.
        - Maximum drawdown uses daily cumulative profits.
        - Capital investment and financing costs are excluded.
        - Additional market participation costs are excluded.
        - Historical performance does not guarantee
          future profitability.
        """
    )