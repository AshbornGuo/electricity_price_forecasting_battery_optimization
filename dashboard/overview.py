"""
Project Overview Page

This module presents the project objectives, system
architecture, key performance indicators, and annual
trading performance.
"""

from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px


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
st.title("Electricity Trading & Battery Optimization")

st.caption(
    "Netherlands | Day-ahead Market | 2022–2025"
)

st.markdown(
    """
    An end-to-end predict-then-optimize framework combining
    electricity price forecasting, mathematical optimization,
    and historical trading simulation to support battery
    energy storage operations.
    """
)

st.divider()


# Key performance indicators
st.subheader("Key Results")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Best Annual Simulated Profit",
    f"€{best_trading['Annual_Net_Profit'] / 1e6:.2f}M",
    f"{profit_improvement:.2f}% vs Daily Naive"
)

col2.metric(
    "Profit Capture Ratio",
    f"{best_trading['Profit_Capture_Ratio']:.2f}%"
)

col3.metric(
    "Best Forecast MAE",
    f"{best_forecast['MAE']:.2f} EUR/MWh",
    f"-{best_forecast['MAE_Improvement_Percent']:.2f}% error",
    delta_color="inverse"
)

col4.metric(
    "Forecasting Methods",
    len(forecast_df)
)

st.caption(
    "Results are based on historical simulations "
    "using the independent 2025 test dataset."
)

st.divider()


# Project architecture
st.subheader("System Architecture")

st.graphviz_chart(
    """
    digraph {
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

        A [label="Data Collection\\nENTSO-E"];
        B [label="Data Processing\\nFeature Engineering"];
        C [label="Price Forecasting\\nML & Statistical Models"];
        D [label="Battery Optimization\\nMILP & HiGHS"];
        E [label="Trading Backtesting\\nPerformance Analysis"];

        A -> B -> C -> D -> E;
    }
    """
)

st.divider()


# Project methodology
st.subheader("Project Methodology")

col1, col2 = st.columns(2)

with col1:

    st.markdown(
        """
        **Data & Forecasting**

        - Dutch electricity market data from ENTSO-E
        - Hourly electricity price forecasting
        - Load, wind and solar generation forecasts
        - Eight forecasting methods
        - Expanding-window cross-validation
        - Hyperparameter optimization
        """
    )

with col2:

    st.markdown(
        """
        **Optimization & Backtesting**

        - Mixed-integer linear programming
        - Optimal battery charging and discharging
        - Battery efficiency and degradation costs
        - Daily trading simulation
        - Perfect Foresight benchmark
        - Economic performance and risk analysis
        """
    )

st.divider()


# Annual trading performance
st.subheader("Annual Trading Performance")

plot_df = profit_df.sort_values(
    "Annual_Net_Profit",
    ascending=True
).copy()

plot_df["Profit_Million"] = (
    plot_df["Annual_Net_Profit"] / 1e6
)

plot_df["Category"] = plot_df["Model"].apply(
    lambda name: (
        "Theoretical Benchmark"
        if name == "Perfect Foresight"
        else "Forecast-based Strategy"
    )
)

fig = px.bar(
    plot_df,
    x="Profit_Million",
    y="Model",
    orientation="h",
    color="Category",
    text="Profit_Million",
    color_discrete_map={
        "Theoretical Benchmark": "#94A3B8",
        "Forecast-based Strategy": "#2563EB"
    },
    labels={
        "Profit_Million": "Annual Net Profit (Million EUR)",
        "Model": "Forecasting Method"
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
    use_container_width=True
)

st.caption(
    "Perfect Foresight represents a theoretical upper bound "
    "under the same battery operating constraints. "
    "Simulated profits exclude capital investment, financing "
    "and additional market participation costs."
)

st.divider()


# Technology stack
st.subheader("Technology Stack")

st.markdown(
    """
    `Python` · `Pandas` · `NumPy` · `Scikit-learn` ·
    `XGBoost` · `LightGBM` · `Statsmodels` ·
    `Optuna` · `HiGHS` · `Streamlit` · `Gurobi` · `Plotly`
    """
)