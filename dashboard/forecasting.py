
"""
Electricity Price Forecasting Dashboard

This module presents forecasting performance, model
comparisons, interactive historical price predictions,
and monthly forecasting error analysis with bilingual support.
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
st.title(t("forecasting_title"))

st.caption(
    t("forecasting_caption")
)

st.markdown(
    t("forecasting_description")
)

st.divider()


# Key forecasting results
st.subheader(t("forecasting_performance"))

best_model = metrics_df.loc[
    metrics_df["MAE"].idxmin()
]

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    t("best_model_by_mae"),
    translate_model(best_model["Model"])
)

col2.metric(
    t("best_mae"),
    f"{best_model['MAE']:.2f} EUR/MWh"
)

col3.metric(
    t("mae_improvement"),
    f"{best_model['MAE_Improvement_Percent']:.2f}%"
)

col4.metric(
    t("evaluation_samples"),
    f"{int(best_model['Evaluation_Samples']):,}"
)

st.caption(
    t("common_evaluation_caption")
)

st.divider()


# Model performance comparison
st.subheader(t("model_comparison"))

metric_labels = {
    "MAE": t("mae_label"),
    "RMSE": t("rmse_label"),
    "R2": t("r2_label")
}

selected_metric = st.selectbox(
    t("evaluation_metric"),
    ["MAE", "RMSE", "R2"],
    format_func=lambda metric: metric_labels[metric],
    key="forecasting_evaluation_metric"
)

comparison_df = metrics_df.sort_values(
    selected_metric,
    ascending=(selected_metric == "R2")
).copy()

best_metric_index = (
    comparison_df[selected_metric].idxmax()
    if selected_metric == "R2"
    else comparison_df[selected_metric].idxmin()
)

comparison_df["Category"] = t("other_models")

comparison_df.loc[
    best_metric_index, "Category"
] = t("best_model")

comparison_df["Model_Display"] = (
    comparison_df["Model"].apply(translate_model)
)

fig = px.bar(
    comparison_df,
    x=selected_metric,
    y="Model_Display",
    orientation="h",
    color="Category",
    text=selected_metric,
    color_discrete_map={
        t("best_model"): "#16A34A",
        t("other_models"): "#2563EB"
    },
    labels={
        selected_metric: metric_labels[selected_metric],
        "Model_Display": t("forecasting_method"),
        "Category": t("model")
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
    width="stretch"
)


# Detailed model performance table
st.markdown(
    f"#### {t('detailed_performance_metrics')}"
)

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
].sort_values("MAE").copy()

display_df["Model"] = (
    display_df["Model"].apply(translate_model)
)

st.dataframe(
    display_df,
    hide_index=True,
    width="stretch",
    column_config={
        "Model": st.column_config.TextColumn(
            t("model")
        ),
        "MAE": st.column_config.NumberColumn(
            t("mae_label"),
            format="%.2f"
        ),
        "RMSE": st.column_config.NumberColumn(
            t("rmse_label"),
            format="%.2f"
        ),
        "R2": st.column_config.NumberColumn(
            t("r2_label"),
            format="%.4f"
        ),
        "MAE_Improvement_Percent":
            st.column_config.NumberColumn(
                t("mae_improvement_percent"),
                format="%.2f"
            ),
        "Fit_Time_Seconds":
            st.column_config.NumberColumn(
                t("training_time"),
                format="%.4f"
            ),
        "Prediction_Time_Seconds":
            st.column_config.NumberColumn(
                t("prediction_time"),
                format="%.4f"
            )
    }
)

st.divider()


# Interactive historical price forecasting
st.subheader(t("interactive_forecasting"))

st.markdown(
    t("interactive_forecasting_description")
)

col1, col2 = st.columns(2)

with col1:

    selected_models = st.multiselect(
        t("forecasting_methods"),
        options=models,
        default=["SARIMAX", "Random Forest"],
        format_func=translate_model,
        key="forecasting_selected_models"
    )

with col2:

    selected_dates = st.date_input(
        t("delivery_date_range"),
        value=(
            date(2025, 1, 1),
            date(2025, 1, 7)
        ),
        min_value=date(2025, 1, 1),
        max_value=date(2025, 12, 31),
        key="forecasting_selected_dates"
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
            name=t("actual_price"),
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
                name=translate_model(model),
                mode="lines",
                line=dict(width=1.8)
            )
        )

    fig.update_layout(
        height=500,
        xaxis_title=t("delivery_time"),
        yaxis_title=t("electricity_price"),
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
        width="stretch"
    )


    # Performance within selected date range
    st.markdown(
        f"#### {t('selected_period_performance')}"
    )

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

    # Localize model names for display
    period_df["Model"] = (
        period_df["Model"].apply(translate_model)
    )

    st.dataframe(
        period_df.round(2),
        hide_index=True,
        width="stretch",
        column_config={
            "Model": st.column_config.TextColumn(
                t("model")
            ),
            "MAE (EUR/MWh)": st.column_config.NumberColumn(
                t("mae_label"),
                format="%.2f"
            ),
            "RMSE (EUR/MWh)": st.column_config.NumberColumn(
                t("rmse_label"),
                format="%.2f"
            ),
            "Evaluation Samples": st.column_config.NumberColumn(
                t("evaluation_samples"),
                format="%d"
            )
        }
    )

else:

    st.info(
        t("select_models_and_dates")
    )


st.divider()


# Monthly forecasting performance
st.subheader(t("monthly_forecasting_performance"))

monthly_models = st.multiselect(
    t("select_monthly_models"),
    options=models,
    default=[
        "Daily Naive",
        "Random Forest",
        "LightGBM",
        "SARIMAX"
    ],
    format_func=translate_model,
    key="forecasting_monthly_models"
)

if monthly_models:

    # Create a localized copy for visualization
    monthly_plot_df = monthly_df[
        monthly_models
    ].copy()

    monthly_plot_df = monthly_plot_df.rename(
        columns=translate_model
    )

    fig = px.line(
        monthly_plot_df,
        x=monthly_plot_df.index,
        y=monthly_plot_df.columns.tolist(),
        markers=True,
        labels={
            "x": t("month"),
            "value": t("mae_label"),
            "variable": t("forecasting_method")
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

else:

    st.info(
        t("select_at_least_one_model")
    )


st.divider()


# Forecasting methodology
st.subheader(t("forecasting_methodology"))

with st.expander(t("data_feature_engineering")):

    st.markdown(
        t("forecasting_data_details")
    )

with st.expander(t("model_training_optimization")):

    st.markdown(
        t("forecasting_training_details")
    )

with st.expander(t("evaluation_methodology")):

    st.markdown(
        t("forecasting_evaluation_details")
    )
