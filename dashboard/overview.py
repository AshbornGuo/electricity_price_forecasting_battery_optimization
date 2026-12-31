
"""
Project Overview Page

This module presents the project objectives, system
architecture, key performance indicators, and annual
trading performance with bilingual support.
"""

from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px

from dashboard.translations import t, translate_model


# Project paths
ROOT = Path(__file__).resolve().parents[1]

FORECAST_PATH = (
    ROOT / "results/final_testing/test_results.csv"
)

PROFIT_PATH = (
    ROOT / "results/battery_backtesting/analysis/annual_performance.csv"
)


# Load experimental results
@st.cache_data
def load_results():

    forecast_df = pd.read_csv(FORECAST_PATH)
    profit_df = pd.read_csv(PROFIT_PATH)

    return forecast_df, profit_df


forecast_df, profit_df = load_results()


# Identify best-performing models
best_forecast = forecast_df.loc[
    forecast_df["MAE"].idxmin()
]

trading_df = profit_df[
    profit_df["Model"] != "Perfect Foresight"
]

best_trading = trading_df.loc[
    trading_df["Annual_Net_Profit"].idxmax()
]

baseline = trading_df.loc[
    trading_df["Model"] == "Daily Naive",
    "Annual_Net_Profit"
].iloc[0]

profit_improvement = (
    (best_trading["Annual_Net_Profit"] - baseline)
    / baseline * 100
)


# Page title
st.title(t("app_title"))

st.caption(
    t("overview_caption")
)

st.markdown(
    t("overview_description")
)

st.divider()


# Key performance indicators
st.subheader(t("key_results"))

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    t("best_annual_profit"),
    f"€{best_trading['Annual_Net_Profit'] / 1e6:.2f}M",
    f"{profit_improvement:.2f}% {t('vs_daily_naive')}"
)

col2.metric(
    t("profit_capture_ratio"),
    f"{best_trading['Profit_Capture_Ratio']:.2f}%"
)

col3.metric(
    t("best_forecast_mae"),
    f"{best_forecast['MAE']:.2f} EUR/MWh",
    f"-{best_forecast['MAE_Improvement_Percent']:.2f}% {t('error')}",
    delta_color="inverse"
)

col4.metric(
    t("forecasting_methods"),
    len(forecast_df)
)

st.caption(
    t("results_caption")
)

st.divider()


# Project architecture
st.subheader(t("system_architecture"))

st.graphviz_chart(
    f"""
    digraph {{
        rankdir=LR;
        node [
            shape=box,
            style="rounded,filled",
            fillcolor="#E8F0FE",
            color="#64748B",
            fontname="Arial",
            fontcolor="#1E293B"
        ];
        edge [color="#64748B"];

        A [label="{t('data_collection')}\\nENTSO-E"];
        B [label="{t('data_processing')}\\n{t('feature_engineering')}"];
        C [label="{t('forecasting')}\\n{t('ml_statistical_models')}"];
        D [label="{t('optimization')}\\nMILP & HiGHS"];
        E [label="{t('backtesting')}\\n{t('performance')}"];

        A -> B -> C -> D -> E;
    }}
    """
)

st.divider()


# Project methodology
st.subheader(t("project_methodology"))

col1, col2 = st.columns(2)

with col1:

    st.markdown(
        t("data_forecasting_methodology")
    )

with col2:

    st.markdown(
        t("optimization_backtesting_methodology")
    )

st.divider()


# Annual trading performance
st.subheader(t("annual_trading_performance"))

plot_df = profit_df.sort_values(
    "Annual_Net_Profit",
    ascending=True
).copy()

plot_df["Profit_Million"] = (
    plot_df["Annual_Net_Profit"] / 1e6
)

# Localized model names for visualization
plot_df["Model_Display"] = plot_df["Model"].apply(
    translate_model
)

# Localized strategy categories
plot_df["Category"] = plot_df["Model"].apply(
    lambda name: (
        t("theoretical_benchmark")
        if name == "Perfect Foresight"
        else t("forecast_based_strategy")
    )
)

fig = px.bar(
    plot_df,
    x="Profit_Million",
    y="Model_Display",
    orientation="h",
    color="Category",
    text="Profit_Million",
    color_discrete_map={
        t("theoretical_benchmark"): "#94A3B8",
        t("forecast_based_strategy"): "#2563EB"
    },
    labels={
        "Profit_Million": t("annual_net_profit_million"),
        "Model_Display": t("forecasting_method"),
        "Category": t("strategy_category")
    }
)

fig.update_traces(
    texttemplate="€%{text:.2f}M",
    textposition="outside",
    cliponaxis=False
)

fig.update_layout(
    height=450,
    margin=dict(l=20, r=80, t=30, b=20),
    legend_title_text=""
)

st.plotly_chart(
    fig,
    width="stretch"
)

st.caption(
    t("perfect_foresight_caption")
)

st.divider()


# Technology stack
st.subheader(t("technology_stack"))

st.markdown(
    """
    `Python` · `Pandas` · `NumPy` · `Scikit-learn` ·
    `XGBoost` · `LightGBM` · `Statsmodels` ·
    `Optuna` · `HiGHS` · `Streamlit` · `Gurobi` · `Plotly`
    """
)
