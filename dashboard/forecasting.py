"""
Electricity Price Forecasting Dashboard

This module presents forecasting performance, model
comparisons, interactive historical price predictions,
and monthly forecasting error analysis.
"""

from pathlib import Path
from datetime import date

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


# Project paths
ROOT = Path(__file__).resolve().parents[1]

RESULT_DIR = ROOT / "results/final_testing"

TZ = "Europe/Amsterdam"


# Load forecasting results
@st.cache_data
def load_forecasting_data():

    metrics_df = pd.read_csv(
        RESULT_DIR / "test_results.csv"
    )

    predictions_df = pd.read_csv(
        RESULT_DIR / "test_predictions.csv",
        index_col=0
    )

    predictions_df.index = pd.to_datetime(
        predictions_df.index,
        utc=True
    )

    predictions_df.index = (
        predictions_df.index.tz_convert(TZ)
    )

    predictions_df = predictions_df.sort_index()

    monthly_df = pd.read_csv(
        RESULT_DIR / "monthly_mae.csv",
        index_col=0
    )

    return metrics_df, predictions_df, monthly_df


metrics_df, predictions_df, monthly_df = (
    load_forecasting_data()
)

models = metrics_df["Model"].tolist()


# Page title
st.title("Electricity Price Forecasting")

st.caption(
    "Netherlands | Day-ahead Market | 2025 Independent Test"
)

st.markdown(
    """
    Compare baseline, machine learning, and statistical
    forecasting methods using an independent test dataset.
    Explore historical predictions and evaluate model
    performance across different time periods.
    """
)

st.divider()


# Key forecasting results
st.subheader("Forecasting Performance")

best_model = metrics_df.loc[
    metrics_df["MAE"].idxmin()
]

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Best Model by MAE",
    best_model["Model"]
)

col2.metric(
    "Best MAE",
    f"{best_model['MAE']:.2f} EUR/MWh"
)

col3.metric(
    "MAE Improvement",
    f"{best_model['MAE_Improvement_Percent']:.2f}%"
)

col4.metric(
    "Evaluation Samples",
    f"{int(best_model['Evaluation_Samples']):,}"
)

st.caption(
    "All models are compared using the same valid "
    "evaluation timestamps."
)

st.divider()


# Model performance comparison
st.subheader("Model Comparison")

selected_metric = st.selectbox(
    "Evaluation Metric",
    ["MAE", "RMSE", "R2"]
)

metric_labels = {
    "MAE": "MAE (EUR/MWh)",
    "RMSE": "RMSE (EUR/MWh)",
    "R2": "R²"
}

comparison_df = metrics_df.sort_values(
    selected_metric,
    ascending=(selected_metric == "R2")
).copy()

best_metric_index = (
    comparison_df[selected_metric].idxmax()
    if selected_metric == "R2"
    else comparison_df[selected_metric].idxmin()
)

comparison_df["Category"] = "Other Models"

comparison_df.loc[
    best_metric_index, "Category"
] = "Best Model"

fig = px.bar(
    comparison_df,
    x=selected_metric,
    y="Model",
    orientation="h",
    color="Category",
    text=selected_metric,
    color_discrete_map={
        "Best Model": "#16A34A",
        "Other Models": "#2563EB"
    },
    labels={
        selected_metric: metric_labels[selected_metric],
        "Model": "Forecasting Method"
    }
)

fig.update_traces(
    texttemplate="%{text:.4f}",
    textposition="outside",
    cliponaxis=False
)

fig.update_layout(
    height=420,
    showlegend=False,
    margin=dict(l=20, r=80, t=20, b=20)
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# Detailed model performance table
st.markdown("#### Detailed Performance Metrics")

display_df = metrics_df[
    [
        "Model",
        "MAE",
        "RMSE",
        "R2",
        "MAE_Improvement_Percent",
        "Fit_Time_Seconds",
        "Prediction_Time_Seconds"
    ]
].sort_values("MAE")

st.dataframe(
    display_df,
    hide_index=True,
    use_container_width=True,
    column_config={
        "MAE": st.column_config.NumberColumn(
            "MAE (EUR/MWh)",
            format="%.2f"
        ),
        "RMSE": st.column_config.NumberColumn(
            "RMSE (EUR/MWh)",
            format="%.2f"
        ),
        "R2": st.column_config.NumberColumn(
            "R²",
            format="%.4f"
        ),
        "MAE_Improvement_Percent":
            st.column_config.NumberColumn(
                "MAE Improvement (%)",
                format="%.2f"
            ),
        "Fit_Time_Seconds":
            st.column_config.NumberColumn(
                "Training Time (s)",
                format="%.4f"
            ),
        "Prediction_Time_Seconds":
            st.column_config.NumberColumn(
                "Prediction Time (s)",
                format="%.4f"
            )
    }
)

st.divider()


# Interactive historical price forecasting
st.subheader("Interactive Price Forecasting")

st.markdown(
    """
    Select forecasting methods and a historical date range
    to compare predicted electricity prices with actual
    market prices.
    """
)

col1, col2 = st.columns(2)

with col1:

    selected_models = st.multiselect(
        "Forecasting Methods",
        options=models,
        default=["SARIMAX", "Random Forest"]
    )

with col2:

    selected_dates = st.date_input(
        "Delivery Date Range",
        value=(
            date(2025, 1, 1),
            date(2025, 1, 7)
        ),
        min_value=date(2025, 1, 1),
        max_value=date(2025, 12, 31)
    )


if len(selected_dates) == 2 and selected_models:

    start_date, end_date = selected_dates

    filtered_df = predictions_df.loc[
        (predictions_df.index.date >= start_date)
        & (predictions_df.index.date <= end_date)
    ]

    fig = go.Figure()

    # Actual electricity prices
    fig.add_trace(
        go.Scatter(
            x=filtered_df.index,
            y=filtered_df["Actual"],
            name="Actual",
            mode="lines",
            line=dict(
                color="#111827",
                width=3
            )
        )
    )

    # Predicted electricity prices
    for model in selected_models:

        fig.add_trace(
            go.Scatter(
                x=filtered_df.index,
                y=filtered_df[model],
                name=model,
                mode="lines",
                line=dict(width=1.8)
            )
        )

    fig.update_layout(
        height=500,
        xaxis_title="Delivery Time",
        yaxis_title="Electricity Price (EUR/MWh)",
        hovermode="x unified",
        legend_title_text=""
    )

    fig.add_hline(
        y=0,
        line_dash="dash",
        line_color="gray"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


    # Performance within selected date range
    st.markdown("#### Selected Period Performance")

    evaluation_df = filtered_df.loc[
        filtered_df["Common_Evaluation"]
    ]

    period_results = []

    for model in selected_models:

        errors = (
            evaluation_df[model]
            - evaluation_df["Actual"]
        )

        mae = errors.abs().mean()

        rmse = (
            errors.pow(2).mean()
        ) ** 0.5

        period_results.append({
            "Model": model,
            "MAE (EUR/MWh)": mae,
            "RMSE (EUR/MWh)": rmse,
            "Evaluation Samples": len(evaluation_df)
        })

    period_df = pd.DataFrame(
        period_results
    ).sort_values("MAE (EUR/MWh)")

    st.dataframe(
        period_df.round(2),
        hide_index=True,
        use_container_width=True
    )

else:

    st.info(
        "Please select at least one forecasting method "
        "and a complete date range."
    )


st.divider()


# Monthly forecasting performance
st.subheader("Monthly Forecasting Performance")

monthly_models = st.multiselect(
    "Select Models for Monthly Comparison",
    options=models,
    default=[
        "Daily Naive",
        "Random Forest",
        "LightGBM",
        "SARIMAX"
    ]
)

if monthly_models:

    fig = px.line(
        monthly_df,
        x=monthly_df.index,
        y=monthly_models,
        markers=True,
        labels={
            "x": "Month",
            "value": "MAE (EUR/MWh)",
            "variable": "Forecasting Method"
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

else:

    st.info(
        "Please select at least one forecasting method."
    )


st.divider()


# Forecasting methodology
st.subheader("Forecasting Methodology")

with st.expander("Data and Feature Engineering"):

    st.markdown(
        """
        - Data source: ENTSO-E Transparency Platform
        - Electricity market: Netherlands
        - Hourly day-ahead electricity prices
        - Load, wind and solar generation forecasts
        - Temporal and cyclical features
        - Historical price lag features
        - Rolling statistical features
        """
    )

with st.expander("Model Training and Hyperparameter Optimization"):

    st.markdown(
        """
        - Initial training period: 2022–2023
        - Initial validation period: 2024
        - Four-fold expanding-window cross-validation
        - Optuna hyperparameter optimization for
          Random Forest, XGBoost and LightGBM
        - Candidate order selection for SARIMA and SARIMAX
        - Final model training period: 2022–2024
        - Independent testing period: 2025
        """
    )

with st.expander("Evaluation Methodology"):

    st.markdown(
        """
        - Mean Absolute Error (MAE)
        - Root Mean Squared Error (RMSE)
        - Coefficient of Determination (R²)
        - MAE improvement relative to Daily Naive
        - Common evaluation timestamps
        - Daily rolling forecasts for SARIMA and SARIMAX
          without parameter refitting
        """
    )