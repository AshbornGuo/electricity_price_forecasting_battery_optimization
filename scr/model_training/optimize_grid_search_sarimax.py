import os
import time
import json
import warnings

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.tools.sm_exceptions import ConvergenceWarning

from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


def grid_sarimax():

    ### Experiment settings

    RESULT_DIR = "results/optimization/sarimax_cv"

    MAX_ITER = 100

    os.makedirs(RESULT_DIR, exist_ok=True)

    CHECKPOINT_PATH = f"{RESULT_DIR}/fold_results.csv"

    exog_columns = [
        "load_forecast",
        "solar_forecast",
        "wind_offshore_forecast",
        "wind_onshore_forecast"
    ]



    ### Load development data


    train_df = pd.read_csv(
        "data/split/train.csv",
        index_col=0
    )

    val_df = pd.read_csv(
        "data/split/validation.csv",
        index_col=0
    )

    train_df.index = pd.to_datetime(
        train_df.index,
        utc=True
    )

    val_df.index = pd.to_datetime(
        val_df.index,
        utc=True
    )

    df = pd.concat(
        [train_df, val_df]
    ).sort_index()

    assert df.index.is_unique

    df = df.asfreq("h")

    assert df["price"].notna().all()

    local_time = df.index.tz_convert(
        "Europe/Amsterdam"
    )

    assert local_time.year.min() == 2022
    assert local_time.year.max() == 2024

    print("Development dataset:", df.shape)

    print("\nExogenous variables:")
    print(exog_columns)



    ### Create expanding-window CV folds


    fold_dates = [
        ("2023-01-01", "2023-07-01"),
        ("2023-07-01", "2024-01-01"),
        ("2024-01-01", "2024-07-01"),
        ("2024-07-01", "2025-01-01")
    ]

    prepared_folds = []

    for fold_id, (val_start, val_end) in enumerate(
        fold_dates,
        start=1
    ):

        val_start = pd.Timestamp(
            val_start,
            tz="Europe/Amsterdam"
        )

        val_end = pd.Timestamp(
            val_end,
            tz="Europe/Amsterdam"
        )

        fold_train = df.loc[
            local_time < val_start
        ].copy()

        fold_val = df.loc[
            (local_time >= val_start)
            & (local_time < val_end)
        ].copy()

        assert (
            fold_train.index.max()
            < fold_val.index.min()
        )

        # Target variables
        y_train = fold_train["price"].asfreq("h")
        y_val = fold_val["price"].asfreq("h")

        # Exogenous variables
        X_train = fold_train[exog_columns].copy()
        X_val = fold_val[exog_columns].copy()


        # Missing value imputation
    

        imputer = SimpleImputer(
            strategy="median"
        )

        X_train_imputed = imputer.fit_transform(
            X_train
        )

        X_val_imputed = imputer.transform(
            X_val
        )


        # Feature standardization


        scaler = StandardScaler()

        X_train_scaled = scaler.fit_transform(
            X_train_imputed
        )

        X_val_scaled = scaler.transform(
            X_val_imputed
        )

        # Convert arrays back to DataFrames
        X_train = pd.DataFrame(
            X_train_scaled,
            index=y_train.index,
            columns=exog_columns
        )

        X_val = pd.DataFrame(
            X_val_scaled,
            index=y_val.index,
            columns=exog_columns
        )

        assert X_train.index.equals(y_train.index)
        assert X_val.index.equals(y_val.index)

        assert X_train.notna().all().all()
        assert X_val.notna().all().all()

        # Same evaluation mask as previous models
        valid_mask = (
            y_val.notna()
            & fold_val["price_lag_24"].notna()
            & fold_val["price_lag_168"].notna()
        )

        prepared_folds.append({
            "fold_id": fold_id,
            "y_train": y_train,
            "y_val": y_val,
            "X_train": X_train,
            "X_val": X_val,
            "valid_mask": valid_mask
        })

        print(f"\nFold {fold_id}")

        print(
            "Training period:",
            y_train.index.min().tz_convert(
                "Europe/Amsterdam"
            ),
            "to",
            y_train.index.max().tz_convert(
                "Europe/Amsterdam"
            )
        )

        print(
            "Validation period:",
            y_val.index.min().tz_convert(
                "Europe/Amsterdam"
            ),
            "to",
            y_val.index.max().tz_convert(
                "Europe/Amsterdam"
            )
        )

        print("Training samples:", len(y_train))
        print("Validation samples:", len(y_val))

        print("X_train shape:", X_train.shape)
        print("X_val shape:", X_val.shape)



    # Define candidate orders


    candidates = [

        {
            "order": (1, 0, 1),
            "seasonal_order": (1, 0, 1, 24)
        },

        {
            "order": (1, 0, 0),
            "seasonal_order": (1, 0, 0, 24)
        },

        {
            "order": (2, 0, 0),
            "seasonal_order": (1, 0, 0, 24)
        },

        {
            "order": (2, 0, 1),
            "seasonal_order": (1, 0, 1, 24)
        },

        {
            "order": (1, 0, 2),
            "seasonal_order": (1, 0, 1, 24)
        },

        {
            "order": (1, 1, 1),
            "seasonal_order": (1, 0, 1, 24)
        },

        {
            "order": (1, 0, 1),
            "seasonal_order": (1, 1, 0, 24)
        },

        {
            "order": (1, 0, 1),
            "seasonal_order": (0, 0, 1, 24)
        },

        {
            "order": (1, 0, 1),
            "seasonal_order": (1, 0, 0, 24)
        },

        {
            "order": (0, 1, 1),
            "seasonal_order": (0, 1, 1, 24)
        }

    ]

    print("\nNumber of candidates:", len(candidates))

    print(
        "Total planned model fits:",
        len(candidates) * len(prepared_folds)
    )



    ### Evaluate one candidate on one fold


    def evaluate_fold(params, fold):

        y_train = fold["y_train"]
        y_val = fold["y_val"]

        X_train = fold["X_train"]
        X_val = fold["X_val"]

        start_time = time.perf_counter()


        # Fit SARIMAX


        model = SARIMAX(
            y_train,
            exog=X_train,
            order=params["order"],
            seasonal_order=params["seasonal_order"],
            trend="c",
            enforce_stationarity=True,
            enforce_invertibility=True
        )

        with warnings.catch_warnings():

            warnings.simplefilter(
                "always",
                ConvergenceWarning
            )

            fitted_model = model.fit(
                disp=False,
                maxiter=MAX_ITER
            )

        fit_time = (
            time.perf_counter() - start_time
        )

        converged = bool(
            fitted_model.mle_retvals.get(
                "converged",
                False
            )
        )

        print("Converged:", converged)

        print(
            "Fit time:",
            round(fit_time, 2),
            "seconds"
        )


        ### Daily rolling forecast


        current_model = fitted_model

        predictions = []

        forecast_start = time.perf_counter()

        validation_dates = (
            y_val.index
            .tz_convert("Europe/Amsterdam")
            .date
        )

        for date, actual_day in y_val.groupby(
            validation_dates
        ):

            # Exogenous variables for the delivery day
            X_day = X_val.loc[actual_day.index]

            # Forecast the entire delivery day
            daily_pred = current_model.forecast(
                steps=len(actual_day),
                exog=X_day
            )

            predictions.append(
                pd.Series(
                    daily_pred.to_numpy(),
                    index=actual_day.index
                )
            )

            # Update model state without refitting
            current_model = current_model.extend(
                actual_day,
                exog=X_day
            )

        y_pred = pd.concat(
            predictions
        ).sort_index()

        assert y_pred.index.equals(y_val.index)

        forecast_time = (
            time.perf_counter() - forecast_start
        )


        # Evaluate prediction performance


        mask = fold["valid_mask"]

        y_true_eval = y_val.loc[mask]
        y_pred_eval = y_pred.loc[mask]

        mae = mean_absolute_error(
            y_true_eval,
            y_pred_eval
        )

        rmse = np.sqrt(
            mean_squared_error(
                y_true_eval,
                y_pred_eval
            )
        )

        r2 = r2_score(
            y_true_eval,
            y_pred_eval
        )

        return {
            "Fold": fold["fold_id"],
            "MAE": mae,
            "RMSE": rmse,
            "R2": r2,
            "AIC": fitted_model.aic,
            "BIC": fitted_model.bic,
            "Converged": converged,
            "Fit_Time_Seconds": fit_time,
            "Forecast_Time_Seconds": forecast_time
        }



    ### Load previous search results


    if os.path.exists(CHECKPOINT_PATH):

        fold_results_df = pd.read_csv(
            CHECKPOINT_PATH
        )

        all_fold_results = (
            fold_results_df.to_dict("records")
        )

        completed_folds = {
            (
                int(row["Candidate"]),
                int(row["Fold"])
            )
            for row in all_fold_results
            if row["Status"] == "COMPLETE"
        }

        print(
            "\nLoaded completed folds:",
            len(completed_folds)
        )

    else:

        all_fold_results = []

        completed_folds = set()



    ### Run order search


    search_start = time.perf_counter()

    for candidate_id, params in enumerate(
        candidates
    ):

        print("\n" + "=" * 60)

        print(
            f"Candidate {candidate_id + 1}"
            f"/{len(candidates)}"
        )

        print("Order:", params["order"])

        print(
            "Seasonal order:",
            params["seasonal_order"]
        )

        print("=" * 60)

        for fold in prepared_folds:

            fold_id = fold["fold_id"]

            if (
                candidate_id,
                fold_id
            ) in completed_folds:

                print(
                    f"Fold {fold_id}: "
                    f"already completed. Skipping."
                )

                continue

            print(f"\nEvaluating Fold {fold_id}...")

            try:

                result = evaluate_fold(
                    params,
                    fold
                )

                result.update({
                    "Candidate": candidate_id,
                    "Order": str(params["order"]),
                    "Seasonal_Order": str(
                        params["seasonal_order"]
                    ),
                    "Status": "COMPLETE",
                    "Error": ""
                })

                print(
                    "MAE:",
                    round(result["MAE"], 4)
                )

                print(
                    "RMSE:",
                    round(result["RMSE"], 4)
                )

                print(
                    "R2:",
                    round(result["R2"], 4)
                )

            except Exception as e:

                print(
                    f"Candidate {candidate_id}, "
                    f"Fold {fold_id} failed:"
                )

                print(str(e))

                result = {
                    "Candidate": candidate_id,
                    "Fold": fold_id,
                    "Order": str(params["order"]),
                    "Seasonal_Order": str(
                        params["seasonal_order"]
                    ),
                    "MAE": np.nan,
                    "RMSE": np.nan,
                    "R2": np.nan,
                    "AIC": np.nan,
                    "BIC": np.nan,
                    "Converged": False,
                    "Fit_Time_Seconds": np.nan,
                    "Forecast_Time_Seconds": np.nan,
                    "Status": "FAILED",
                    "Error": str(e)
                }

            # Replace previous record if retrying
            all_fold_results = [

                row for row in all_fold_results

                if not (
                    int(row["Candidate"]) == candidate_id
                    and int(row["Fold"]) == fold_id
                )

            ]

            all_fold_results.append(result)

            # Save checkpoint after every fold
            fold_results_df = pd.DataFrame(
                all_fold_results
            )

            # Write temporary file before replacing checkpoint
            temp_path = CHECKPOINT_PATH + ".tmp"

            fold_results_df.to_csv(
                temp_path,
                index=False
            )

            os.replace(
                temp_path,
                CHECKPOINT_PATH
            )

            print("Checkpoint saved.")


    search_time = (
        time.perf_counter() - search_start
    )

    print("\nOrder search completed.")

    print(
        "Current session search time:",
        round(search_time / 3600, 2),
        "hours"
    )


    ### Summarize candidate performance


    fold_results_df = pd.DataFrame(
        all_fold_results
    )

    candidate_results = []

    for candidate_id, params in enumerate(
        candidates
    ):

        candidate_folds = fold_results_df.loc[
            (
                fold_results_df["Candidate"]
                == candidate_id
            )
            & (
                fold_results_df["Status"]
                == "COMPLETE"
            )
        ].copy()

        if len(candidate_folds) != 4:

            print(
                f"Candidate {candidate_id}: "
                f"incomplete CV results."
            )

            continue

        all_converged = (
            candidate_folds["Converged"]
            .astype(str)
            .str.lower()
            .eq("true")
            .all()
        )

        candidate_results.append({
            "Candidate": candidate_id,
            "Order": str(params["order"]),
            "Seasonal_Order": str(
                params["seasonal_order"]
            ),
            "Mean_MAE": candidate_folds["MAE"].mean(),
            "Std_MAE": candidate_folds["MAE"].std(
                ddof=0
            ),
            "Mean_RMSE": candidate_folds["RMSE"].mean(),
            "Mean_R2": candidate_folds["R2"].mean(),
            "Mean_AIC": candidate_folds["AIC"].mean(),
            "Mean_BIC": candidate_folds["BIC"].mean(),
            "All_Converged": all_converged,
            "Total_Fit_Time_Seconds": (
                candidate_folds[
                    "Fit_Time_Seconds"
                ].sum()
            )
        })

    candidate_results_df = pd.DataFrame(
        candidate_results
    )

    if candidate_results_df.empty:

        raise RuntimeError(
            "No candidate completed all four folds."
        )

    candidate_results_df = (
        candidate_results_df
        .sort_values("Mean_MAE")
        .reset_index(drop=True)
    )

    print("\nAll Candidate Results:")

    print(
        candidate_results_df[
            [
                "Candidate",
                "Order",
                "Seasonal_Order",
                "Mean_MAE",
                "Mean_RMSE",
                "Mean_R2",
                "All_Converged"
            ]
        ].round(4).to_string(index=False)
    )

    candidate_results_df.to_csv(
        f"{RESULT_DIR}/candidate_results.csv",
        index=False
    )



    ### Select best valid candidate


    valid_candidates = candidate_results_df.loc[
        candidate_results_df["All_Converged"]
    ].copy()

    if valid_candidates.empty:

        raise RuntimeError(
            "No candidate converged on all four folds. "
            "Check convergence before selecting a model."
        )

    best_row = valid_candidates.iloc[0]

    best_candidate_id = int(
        best_row["Candidate"]
    )

    best_params = candidates[
        best_candidate_id
    ]

    print("\nBest candidate:", best_candidate_id)

    print(
        "Best Mean CV MAE:",
        best_row["Mean_MAE"]
    )

    print("Best parameters:", best_params)


    ### Compare default and optimized SARIMAX


    default_cv_results = fold_results_df.loc[
        (
            fold_results_df["Candidate"] == 0
        )
        & (
            fold_results_df["Status"] == "COMPLETE"
        )
    ].sort_values("Fold")

    optimized_cv_results = fold_results_df.loc[
        (
            fold_results_df["Candidate"]
            == best_candidate_id
        )
        & (
            fold_results_df["Status"] == "COMPLETE"
        )
    ].sort_values("Fold")

    print("\nOptimized SARIMAX CV Results:")

    print(
        optimized_cv_results[
            [
                "Fold",
                "MAE",
                "RMSE",
                "R2",
                "Converged"
            ]
        ].round(4)
    )


    def summarize_cv(results, model_name):

        return {
            "Model": model_name,
            "Mean_MAE": results["MAE"].mean(),
            "Std_MAE": results["MAE"].std(ddof=0),
            "Mean_RMSE": results["RMSE"].mean(),
            "Mean_R2": results["R2"].mean(),
            "All_Converged": (
                results["Converged"]
                .astype(str)
                .str.lower()
                .eq("true")
                .all()
            )
        }


    if len(default_cv_results) == 4:

        comparison_df = pd.DataFrame([

            summarize_cv(
                default_cv_results,
                "SARIMAX Default"
            ),

            summarize_cv(
                optimized_cv_results,
                "SARIMAX Optimized"
            )

        ])

        default_mean_mae = (
            default_cv_results["MAE"].mean()
        )

        optimized_mean_mae = (
            optimized_cv_results["MAE"].mean()
        )

        improvement = (
            (default_mean_mae - optimized_mean_mae)
            / default_mean_mae
            * 100
        )

        print("\nBefore vs After Optimization:")

        print(comparison_df.round(4))

        print(
            f"\nMean CV MAE Improvement: "
            f"{improvement:.2f}%"
        )

        comparison_df.to_csv(
            f"{RESULT_DIR}/comparison.csv",
            index=False
        )

    else:

        print(
            "\nDefault candidate did not complete "
            "all four folds."
        )



    ### Save best parameters


    with open(
        f"{RESULT_DIR}/best_params.json",
        "w"
    ) as f:

        json.dump(
            best_params,
            f,
            indent=4
        )

    fixed_params = {
        "trend": "c",
        "enforce_stationarity": True,
        "enforce_invertibility": True,
        "maxiter": MAX_ITER,
        "exog_columns": exog_columns,
        "imputation_strategy": "median",
        "scaling": "StandardScaler"
    }

    with open(
        f"{RESULT_DIR}/fixed_params.json",
        "w"
    ) as f:

        json.dump(
            fixed_params,
            f,
            indent=4
        )

    default_cv_results.to_csv(
        f"{RESULT_DIR}/default_cv_results.csv",
        index=False
    )

    optimized_cv_results.to_csv(
        f"{RESULT_DIR}/optimized_cv_results.csv",
        index=False
    )

    print("\nResults saved successfully.")



    ### Plot candidate comparison


    plot_df = candidate_results_df.sort_values(
        "Candidate"
    )

    colors = [

        "gray" if not row["All_Converged"]

        else "tab:orange"
        if row["Candidate"] == best_candidate_id

        else "tab:blue"

        for _, row in plot_df.iterrows()

    ]

    plt.figure(figsize=(12, 5))

    plt.bar(
        plot_df["Candidate"].astype(str),
        plot_df["Mean_MAE"],
        color=colors
    )

    if len(default_cv_results) == 4:

        plt.axhline(
            default_cv_results["MAE"].mean(),
            linestyle="--",
            label="Default SARIMAX"
        )

        plt.legend()

    plt.xlabel("Candidate ID")

    plt.ylabel("Mean CV MAE (EUR/MWh)")

    plt.title(
        "SARIMAX Order Search (4-Fold CV)"
    )

    plt.tight_layout()

    plt.savefig(
        f"{RESULT_DIR}/candidate_comparison.png",
        dpi=300
    )

    plt.show()



    ### Plot performance across folds


    if len(default_cv_results) == 4:

        x = np.arange(4)

        width = 0.35

        plt.figure(figsize=(12, 5))

        plt.bar(
            x - width / 2,
            default_cv_results["MAE"],
            width,
            label="Default SARIMAX"
        )

        plt.bar(
            x + width / 2,
            optimized_cv_results["MAE"],
            width,
            label="Optimized SARIMAX"
        )

        plt.xticks(
            x,
            [
                "Fold 1",
                "Fold 2",
                "Fold 3",
                "Fold 4"
            ]
        )

        plt.xlabel("Validation Fold")
        plt.ylabel("MAE (EUR/MWh)")

        plt.title(
            "SARIMAX Performance Across Folds"
        )

        plt.legend()

        plt.tight_layout()

        plt.savefig(
            f"{RESULT_DIR}/fold_comparison.png",
            dpi=300
        )

        plt.show()  


if __name__ == "__main__":
    grid_sarimax()

###
# Order search completed.
# Current session search time: 3.06 hours

# All Candidate Results:
#  Candidate     Order Seasonal_Order  Mean_MAE  Mean_RMSE  Mean_R2  All_Converged
#          4 (1, 0, 2)  (1, 0, 1, 24)   18.7448    28.5170   0.6434          False
#          0 (1, 0, 1)  (1, 0, 1, 24)   19.4456    29.2583   0.6238          False
#          5 (1, 1, 1)  (1, 0, 1, 24)   19.4628    29.0927   0.6241          False
#          9 (0, 1, 1)  (0, 1, 1, 24)   19.6591    29.4836   0.6195           True
#          3 (2, 0, 1)  (1, 0, 1, 24)   20.3000    30.1335   0.6003          False
#          6 (1, 0, 1)  (1, 1, 0, 24)   21.1497    31.9653   0.5506           True
#          1 (1, 0, 0)  (1, 0, 0, 24)   32.1138    42.2112   0.1444           True
#          8 (1, 0, 1)  (1, 0, 0, 24)   32.6125    42.7051   0.1242          False
#          2 (2, 0, 0)  (1, 0, 0, 24)   32.7014    42.8470   0.1112          False
#          7 (1, 0, 1)  (0, 0, 1, 24)   35.4814    46.5130  -0.0672          False

# Best candidate: 9
# Best Mean CV MAE: 19.659060470788475
# Best parameters: {'order': (0, 1, 1), 'seasonal_order': (0, 1, 1, 24)}

# Optimized SARIMAX CV Results:
#     Fold      MAE     RMSE      R2  Converged
# 36     1  20.5801  28.2837  0.6480       True
# 37     2  21.2655  31.5337  0.5789       True
# 38     3  15.3768  21.6746  0.6543       True
# 39     4  21.4138  36.4422  0.5967       True

# Before vs After Optimization:
#                Model  Mean_MAE  Std_MAE  Mean_RMSE  Mean_R2  All_Converged
# 0    SARIMAX Default   19.4456   2.3471    29.2583   0.6238          False
# 1  SARIMAX Optimized   19.6591   2.4923    29.4836   0.6195           True

# Mean CV MAE Improvement: -1.10%

# Results saved successfully.