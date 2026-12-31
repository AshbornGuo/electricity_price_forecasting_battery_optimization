"""
Performance Analysis Dashboard

This module evaluates the economic performance and risk
of forecast-based battery trading strategies, including
profit capture ratios, opportunity losses, daily profit
distributions, maximum drawdowns, and risk-return trade-offs.
"""

from pathlib import Path

from dashboard.translations import t, translate_model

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
st.title(t('perf_01'))

st.caption(
    t('perf_49')
)

st.markdown(
    t('perf_50')
)

st.divider()


# Key economic performance indicators
st.subheader(t('perf_02'))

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
    t('perf_03'),
    f"€{best_profit['Annual_Net_Profit'] / 1e6:.2f}M"
)

col1.caption(translate_model(best_profit["Model"]))

col2.metric(
    t('perf_04'),
    f"{best_capture['Profit_Capture_Ratio']:.2f}%"
)

col2.caption(translate_model(best_capture["Model"]))

col3.metric(
    t('perf_05'),
    f"€{lowest_drawdown['Maximum_Drawdown']:,.2f}"
)

col3.caption(translate_model(lowest_drawdown["Model"]))

col4.metric(
    t('perf_06'),
    f"{best_profitable_days['Profitable_Days_Ratio']:.2f}%"
)

col4.caption(translate_model(best_profitable_days["Model"]))

st.caption(
    t('perf_51')
)

st.divider()


# Model selection
selected_models = st.multiselect(
    t('perf_07'),
    options=models,
    default=models,
    format_func=translate_model,
    key="performance_selected_models"
)

if not selected_models:

    st.info(t('perf_08'))

    st.stop()


filtered_annual = strategy_df.loc[
    strategy_df["Model"].isin(selected_models)
].copy()

filtered_daily = daily_df.loc[
    daily_df["Model"].isin(selected_models)
].copy()


# Profit capture ratio
st.subheader(t('perf_09'))

st.markdown(
    t('perf_52')
)

capture_df = filtered_annual.sort_values(
    "Profit_Capture_Ratio"
)

capture_df = capture_df.copy()
capture_df["Model_Display"] = capture_df["Model"].map(translate_model)

fig = px.bar(
    capture_df,
    x="Profit_Capture_Ratio",
    y="Model_Display",
    orientation="h",
    color="Model_Display",
    text="Profit_Capture_Ratio",
    color_discrete_map={translate_model(k): v for k, v in MODEL_COLORS.items()},
    labels={
        "Profit_Capture_Ratio": t('perf_10'),
        "Model_Display": t('perf_11')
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
    annotation_text=t("perf_pf")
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
    categoryarray=capture_df["Model_Display"].tolist()
)

st.plotly_chart(
    fig,
    width="stretch"
)

st.divider()


# Opportunity loss
st.subheader(t('perf_12'))

st.markdown(
    t('perf_53')
)

loss_df = filtered_annual.sort_values(
    "Opportunity_Loss",
    ascending=False
)

loss_df = loss_df.copy()
loss_df["Model_Display"] = loss_df["Model"].map(translate_model)

fig = px.bar(
    loss_df,
    x="Opportunity_Loss",
    y="Model_Display",
    orientation="h",
    color="Model_Display",
    text="Opportunity_Loss",
    color_discrete_map={translate_model(k): v for k, v in MODEL_COLORS.items()},
    labels={
        "Opportunity_Loss": t('perf_13'),
        "Model_Display": t('perf_11')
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
    categoryarray=loss_df["Model_Display"].tolist()
)

st.plotly_chart(
    fig,
    width="stretch"
)

st.divider()


# Daily profit distribution
st.subheader(t('perf_14'))

st.markdown(
    t('perf_54')
)

filtered_daily = filtered_daily.copy()
filtered_daily["Model_Display"] = filtered_daily["Model"].map(translate_model)

fig = px.box(
    filtered_daily,
    x="Model_Display",
    y="Realized_Profit",
    color="Model_Display",
    color_discrete_map={translate_model(k): v for k, v in MODEL_COLORS.items()},
    points="outliers",
    labels={
        "Model_Display": t('perf_11'),
        "Realized_Profit": t('perf_15')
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
    width="stretch"
)

st.divider()


# Maximum drawdown analysis
st.subheader(t('perf_16'))

st.markdown(
    t('perf_55')
)

drawdown_df = filtered_annual.sort_values(
    "Maximum_Drawdown",
    ascending=False
)

drawdown_df = drawdown_df.copy()
drawdown_df["Model_Display"] = drawdown_df["Model"].map(translate_model)

fig = px.bar(
    drawdown_df,
    x="Maximum_Drawdown",
    y="Model_Display",
    orientation="h",
    color="Model_Display",
    text="Maximum_Drawdown",
    color_discrete_map={translate_model(k): v for k, v in MODEL_COLORS.items()},
    labels={
        "Maximum_Drawdown": t('perf_17'),
        "Model_Display": t('perf_11')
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
    categoryarray=drawdown_df["Model_Display"].tolist()
)

st.plotly_chart(
    fig,
    width="stretch"
)


# Drawdown over time
st.markdown(t('perf_18'))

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

drawdown_daily = drawdown_daily.copy()
drawdown_daily["Model_Display"] = drawdown_daily["Model"].map(translate_model)

fig = px.line(
    drawdown_daily,
    x="Date",
    y="Drawdown",
    color="Model_Display",
    color_discrete_map={translate_model(k): v for k, v in MODEL_COLORS.items()},
    labels={
        "Date": t('perf_19'),
        "Drawdown": t('perf_20'),
        "Model_Display": t('perf_11')
    }
)

fig.update_layout(
    height=450,
    hovermode="x unified",
    legend_title_text=""
)

st.plotly_chart(
    fig,
    width="stretch"
)

st.caption(
    t('perf_56')
)

st.divider()


# Profitable days analysis
st.subheader(t('perf_21'))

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
        "Profitable_Days": t('perf_22'),
        "Loss_Making_Days": t('perf_23'),
        "Zero_Profit_Days": t('perf_24')
    })
)

profitability_df = profitability_df.copy()
profitability_df["Model_Display"] = profitability_df["Model"].map(translate_model)

fig = px.bar(
    profitability_df,
    x="Model_Display",
    y="Number_of_Days",
    color="Trading_Result",
    barmode="stack",
    color_discrete_map={
        t('perf_22'): "#16A34A",
        t('perf_23'): "#DC2626",
        t('perf_24'): "#94A3B8"
    },
    labels={
        "Model_Display": t('perf_11'),
        "Number_of_Days": t('perf_25'),
        "Trading_Result": t('perf_26')
    }
)

fig.update_layout(
    height=450,
    legend_title_text=""
)

st.plotly_chart(
    fig,
    width="stretch"
)

st.divider()


# Risk-return trade-off
st.subheader(t('perf_27'))

risk_metric = st.selectbox(
    t('perf_28'),
    options=[
        "Maximum_Drawdown",
        "Daily_Profit_Std"
    ],
    format_func=lambda value: {
        "Maximum_Drawdown": t('perf_16'),
        "Daily_Profit_Std": t('perf_29')
    }[value],
    key="performance_risk_metric"
)

risk_labels = {
    "Maximum_Drawdown": t('perf_17'),
    "Daily_Profit_Std": t('perf_30')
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
        t('perf_31')
        if model in pareto_models
        else t('perf_32')
    )
)

risk_df = risk_df.copy()
risk_df["Model_Display"] = risk_df["Model"].map(translate_model)

fig = px.scatter(
    risk_df,
    x=risk_metric,
    y="Annual_Profit_Million",
    color="Pareto_Status",
    text="Model_Display",
    hover_data=[
        "Profit_Capture_Ratio",
        "Profitable_Days_Ratio"
    ],
    color_discrete_map={
        t('perf_31'): "#16A34A",
        t('perf_32'): "#94A3B8"
    },
    labels={
        risk_metric: risk_labels[risk_metric],
        "Annual_Profit_Million": t('perf_33'),
        "Model_Display": t("perf_11"),
        "Profit_Capture_Ratio": t("perf_10"),
        "Profitable_Days_Ratio": t("perf_41"),
        "Pareto_Status": t('perf_34')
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
            name=t('perf_35'),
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
    width="stretch"
)

st.markdown(
    t('perf_36')
    + ", ".join(map(translate_model, pareto_models))
)

st.caption(
    t('perf_57')
)

st.divider()


# Overall performance comparison
st.subheader(t('perf_37'))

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

display_local = display_df.copy()
display_local["Model"] = display_local["Model"].map(translate_model)

st.dataframe(
    display_local,
    hide_index=True,
    width="stretch",
    column_config={
        "Model": st.column_config.TextColumn(t("perf_11")),
        "Annual_Net_Profit":
            st.column_config.NumberColumn(
                t('perf_38'),
                format="%.2f"
            ),
        "Average_Daily_Profit":
            st.column_config.NumberColumn(
                t('perf_39'),
                format="%.2f"
            ),
        "Daily_Profit_Std":
            st.column_config.NumberColumn(
                t('perf_40'),
                format="%.2f"
            ),
        "Profitable_Days_Ratio":
            st.column_config.NumberColumn(
                t('perf_41'),
                format="%.2f"
            ),
        "Maximum_Drawdown":
            st.column_config.NumberColumn(
                t('perf_17'),
                format="%.2f"
            ),
        "Profit_Capture_Ratio":
            st.column_config.NumberColumn(
                t('perf_42'),
                format="%.2f"
            ),
        "Opportunity_Loss":
            st.column_config.NumberColumn(
                t('perf_43'),
                format="%.2f"
            )
    }
)

st.download_button(
    label=t('perf_44'),
    data=display_df.to_csv(
        index=False
    ).encode("utf-8"),
    file_name="trading_performance_comparison.csv",
    mime="text/csv"
)

st.divider()


# Metric definitions
st.subheader(t('perf_45'))

with st.expander(t('perf_09')):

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
        t('perf_58')
    )

with st.expander(t('perf_12')):

    st.latex(
        r"""
        L =
        \sum_{d=1}^{D}\Pi_d^{PF}
        -
        \sum_{d=1}^{D}\Pi_d^{realized}
        """
    )

    st.markdown(
        t('perf_59')
    )

with st.expander(t('perf_16')):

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
        t('perf_60')
    )

with st.expander(t('perf_46')):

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

with st.expander(t('perf_47')):

    st.markdown(
        t('perf_61')
    )

with st.expander(t('perf_48')):

    st.markdown(
        t('perf_62')
    )