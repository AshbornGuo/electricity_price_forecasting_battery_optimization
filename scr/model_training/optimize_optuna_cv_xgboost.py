import os
import time
import json

import optuna
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from xgboost import XGBRegressor

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


def cv_xgboost():

    ### Experiment settings


    RANDOM_STATE = 42
    N_TRIALS = 200

    RESULT_DIR = "results/optimization/xgboost_cv"

    os.makedirs(RESULT_DIR, exist_ok=True)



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

    local_time = df.index.tz_convert(
        "Europe/Amsterdam"
    )

    assert local_time.year.min() == 2022
    assert local_time.year.max() == 2024

    print("Development dataset:", df.shape)



    #### Create expanding-window CV folds


    fold_dates = [
        ("2023-01-01", "2023-07-01"),
        ("2023-07-01", "2024-01-01"),
        ("2024-01-01", "2024-07-01"),
        ("2024-07-01", "2025-01-01")
    ]

    folds = []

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

        folds.append(
            (fold_train, fold_val)
        )

        print(f"\nFold {fold_id}")

        print(
            "Training period:",
            fold_train.index.min().tz_convert(
                "Europe/Amsterdam"
            ),
            "to",
            fold_train.index.max().tz_convert(
                "Europe/Amsterdam"
            )
        )

        print(
            "Validation period:",
            fold_val.index.min().tz_convert(
                "Europe/Amsterdam"
            ),
            "to",
            fold_val.index.max().tz_convert(
                "Europe/Amsterdam"
            )
        )

        print("Training samples:", len(fold_train))
        print("Validation samples:", len(fold_val))


    ### Prepare features and targets


    prepared_folds = []

    for fold_id, (fold_train, fold_val) in enumerate(
        folds,
        start=1
    ):

        X_train = fold_train.drop(
            columns=["price"]
        )

        y_train = fold_train["price"]

        X_val = fold_val.drop(
            columns=["price"]
        )

        y_val = fold_val["price"]

        # Use the same evaluation mask as Random Forest
        valid_mask = (
            y_val.notna()
            & fold_val["price_lag_24"].notna()
            & fold_val["price_lag_168"].notna()
        )

        prepared_folds.append({
            "fold_id": fold_id,
            "X_train": X_train,
            "y_train": y_train.to_numpy(),
            "X_val": X_val,
            "y_val": y_val.to_numpy(),
            "valid_mask": valid_mask.to_numpy()
        })

    print("\nAll CV folds prepared.")



    #### Cross-validation evaluation function


    def evaluate_cv(params):

        fold_results = []

        for fold in prepared_folds:

            model = XGBRegressor(
                **params,
                objective="reg:squarederror",
                random_state=RANDOM_STATE,
                n_jobs=-1
            )

            model.fit(
                fold["X_train"],
                fold["y_train"]
            )

            y_pred = model.predict(
                fold["X_val"]
            )

            mask = fold["valid_mask"]

            y_true_eval = fold["y_val"][mask]
            y_pred_eval = y_pred[mask]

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

            fold_results.append({
                "Fold": fold["fold_id"],
                "MAE": mae,
                "RMSE": rmse,
                "R2": r2
            })

        return pd.DataFrame(fold_results)


    ### Evaluate default XGBoost


    default_params = {
        "n_estimators": 100,
        "max_depth": 6,
        "learning_rate": 0.3,
        "min_child_weight": 1,
        "subsample": 1.0,
        "colsample_bytree": 1.0,
        "gamma": 0.0,
        "reg_alpha": 0.0,
        "reg_lambda": 1.0
    }

    print("\nEvaluating default XGBoost...")

    start_time = time.perf_counter()

    default_cv_results = evaluate_cv(
        default_params
    )

    default_time = (
        time.perf_counter() - start_time
    )

    default_mean_mae = (
        default_cv_results["MAE"].mean()
    )

    print("\nDefault XGBoost CV Results:")
    print(default_cv_results.round(4))

    print(
        "Default Mean CV MAE:",
        round(default_mean_mae, 4)
    )

    print(
        "Default CV time:",
        round(default_time, 2),
        "seconds"
    )

    default_cv_results.to_csv(
        f"{RESULT_DIR}/default_cv_results.csv",
        index=False
    )


    ### Define Optuna objective function

    def objective(trial):

        params = {

            "n_estimators": trial.suggest_int(
                "n_estimators",
                100,
                500,
                step=50
            ),

            "max_depth": trial.suggest_int(
                "max_depth",
                3,
                10
            ),

            "learning_rate": trial.suggest_float(
                "learning_rate",
                0.01,
                0.3,
                log=True
            ),

            "min_child_weight": trial.suggest_int(
                "min_child_weight",
                1,
                10
            ),

            "subsample": trial.suggest_float(
                "subsample",
                0.6,
                1.0
            ),

            "colsample_bytree": trial.suggest_float(
                "colsample_bytree",
                0.6,
                1.0
            ),

            "gamma": trial.suggest_float(
                "gamma",
                0.0,
                10.0
            ),

            "reg_alpha": trial.suggest_float(
                "reg_alpha",
                0.0,
                10.0
            ),

            "reg_lambda": trial.suggest_float(
                "reg_lambda",
                0.1,
                10.0,
                log=True
            )
        }

        cv_results = evaluate_cv(params)

        mean_mae = cv_results["MAE"].mean()

        trial.set_user_attr(
            "mean_rmse",
            float(cv_results["RMSE"].mean())
        )

        trial.set_user_attr(
            "mean_r2",
            float(cv_results["R2"].mean())
        )

        trial.set_user_attr(
            "std_mae",
            float(cv_results["MAE"].std(ddof=0))
        )

        for _, row in cv_results.iterrows():

            trial.set_user_attr(
                f"fold_{int(row['Fold'])}_mae",
                float(row["MAE"])
            )

        return float(mean_mae)


    ### Create or load Optuna study


    sampler = optuna.samplers.TPESampler(
        seed=RANDOM_STATE
    )

    study = optuna.create_study(
        study_name="xgboost_4fold_cv_v1",
        direction="minimize",
        sampler=sampler,
        storage=f"sqlite:///{RESULT_DIR}/optuna_study.db",
        load_if_exists=True
    )

    # Include default parameters as the first trial
    if len(study.trials) == 0:

        study.enqueue_trial(default_params)


    ### Run hyperparameter optimization


    completed_trials = len(
        study.get_trials(
            deepcopy=False,
            states=[
                optuna.trial.TrialState.COMPLETE
            ]
        )
    )

    remaining_trials = max(
        0,
        N_TRIALS - completed_trials
    )

    print("\nOptimization settings:")
    print("Total trial budget:", N_TRIALS)
    print("Completed trials:", completed_trials)
    print("Remaining trials:", remaining_trials)

    start_time = time.perf_counter()

    if remaining_trials > 0:

        study.optimize(
            objective,
            n_trials=remaining_trials,
            n_jobs=1,
            show_progress_bar=True
        )

    optimization_time = (
        time.perf_counter() - start_time
    )

    print("\nOptimization completed.")

    print(
        "Current session optimization time:",
        round(optimization_time / 3600, 2),
        "hours"
    )

    print(
        "Best Mean CV MAE:",
        study.best_value
    )

    print(
        "Best parameters:",
        study.best_params
    )


    ### Evaluate optimized XGBoost


    best_params = study.best_params

    optimized_cv_results = evaluate_cv(
        best_params
    )

    print("\nOptimized XGBoost CV Results:")

    print(
        optimized_cv_results.round(4)
    )


    ### Compare default and optimized models


    def summarize_cv(results, model_name):

        return {
            "Model": model_name,
            "Mean_MAE": results["MAE"].mean(),
            "Std_MAE": results["MAE"].std(ddof=0),
            "Mean_RMSE": results["RMSE"].mean(),
            "Mean_R2": results["R2"].mean()
        }


    comparison_df = pd.DataFrame([

        summarize_cv(
            default_cv_results,
            "XGBoost Default"
        ),

        summarize_cv(
            optimized_cv_results,
            "XGBoost Optimized"
        )

    ])

    print("\nBefore vs After Optimization:")

    print(comparison_df.round(4))

    optimized_mean_mae = (
        optimized_cv_results["MAE"].mean()
    )

    improvement = (
        (default_mean_mae - optimized_mean_mae)
        / default_mean_mae
        * 100
    )

    print(
        f"\nMean CV MAE Improvement: "
        f"{improvement:.2f}%"
    )


    ### Save optimization results


    optimized_cv_results.to_csv(
        f"{RESULT_DIR}/optimized_cv_results.csv",
        index=False
    )

    comparison_df.to_csv(
        f"{RESULT_DIR}/comparison.csv",
        index=False
    )

    trials_df = study.trials_dataframe()

    trials_df.to_csv(
        f"{RESULT_DIR}/trials.csv",
        index=False
    )

    with open(
        f"{RESULT_DIR}/best_params.json",
        "w"
    ) as f:

        json.dump(
            best_params,
            f,
            indent=4
        )

    print("\nResults saved successfully.")


    ### Plot optimization history


    completed_trial_list = study.get_trials(
        deepcopy=False,
        states=[
            optuna.trial.TrialState.COMPLETE
        ]
    )

    trial_numbers = [
        trial.number
        for trial in completed_trial_list
    ]

    trial_values = [
        trial.value
        for trial in completed_trial_list
    ]

    best_so_far = np.minimum.accumulate(
        trial_values
    )

    plt.figure(figsize=(12, 5))

    plt.scatter(
        trial_numbers,
        trial_values,
        alpha=0.6,
        label="Trial Mean CV MAE"
    )

    plt.plot(
        trial_numbers,
        best_so_far,
        linewidth=2,
        label="Best Mean CV MAE So Far"
    )

    plt.axhline(
        default_mean_mae,
        linestyle="--",
        label="Default XGBoost"
    )

    plt.xlabel("Trial")

    plt.ylabel(
        "Mean CV MAE (EUR/MWh)"
    )

    plt.title(
        "XGBoost Hyperparameter Optimization (4-Fold CV)"
    )

    plt.legend()

    plt.tight_layout()

    plt.savefig(
        f"{RESULT_DIR}/optimization_history.png",
        dpi=300
    )

    plt.show()


    ### Plot performance across folds


    x = np.arange(
        len(default_cv_results)
    )

    width = 0.35

    plt.figure(figsize=(12, 5))

    plt.bar(
        x - width / 2,
        default_cv_results["MAE"],
        width,
        label="Default XGBoost"
    )

    plt.bar(
        x + width / 2,
        optimized_cv_results["MAE"],
        width,
        label="Optimized XGBoost"
    )

    plt.xticks(
        x,
        [
            f"Fold {i}"
            for i in default_cv_results["Fold"]
        ]
    )

    plt.xlabel("Validation Fold")
    plt.ylabel("MAE (EUR/MWh)")

    plt.title(
        "XGBoost Performance Across Folds"
    )

    plt.legend()

    plt.tight_layout()

    plt.savefig(
        f"{RESULT_DIR}/fold_comparison.png",
        dpi=300
    )

    plt.show()


if __name__ == "__main__":
    cv_xgboost()

###Current session search time: 1.12 hours

# All Candidate Results:
#  Candidate     Order Seasonal_Order  Mean_MAE  Mean_RMSE  Mean_R2  All_Converged
#          3 (2, 0, 1)  (1, 0, 1, 24)   21.0777    32.8364   0.5257           True
#          0 (1, 0, 1)  (1, 0, 1, 24)   21.1171    32.9029   0.5237           True
#          4 (1, 0, 2)  (1, 0, 1, 24)   21.1889    33.0109   0.5206           True
#          9 (0, 1, 1)  (0, 1, 1, 24)   21.5687    32.7476   0.5284           True
#          5 (1, 1, 1)  (1, 0, 1, 24)   21.7243    33.2117   0.5136           True
#          6 (1, 0, 1)  (1, 1, 0, 24)   23.8451    37.0473   0.3927           True
#          1 (1, 0, 0)  (1, 0, 0, 24)   32.3255    44.0518   0.1029           True
#          8 (1, 0, 1)  (1, 0, 0, 24)   34.0838    45.8378   0.0218           True
#          2 (2, 0, 0)  (1, 0, 0, 24)   34.6215    46.3866  -0.0039           True
#          7 (1, 0, 1)  (0, 0, 1, 24)   42.8245    55.7454  -0.4797           True

# Best candidate: 3
# Best Mean CV MAE: 21.077659724946805
# Best parameters: {'order': (2, 0, 1), 'seasonal_order': (1, 0, 1, 24)}

# Optimized SARIMA CV Results:
#     Fold      MAE     RMSE      R2  Converged
# 12     1  20.7429  30.4732  0.5914       True
# 13     2  21.7284  34.4208  0.4982       True
# 14     3  17.3077  25.4105  0.5249       True
# 15     4  24.5316  41.0411  0.4884       True

# Before vs After Optimization:
#               Model  Mean_MAE  Std_MAE  Mean_RMSE  Mean_R2  All_Converged
# 0    SARIMA Default   21.1171   2.5819    32.9029   0.5237           True
# 1  SARIMA Optimized   21.0777   2.5825    32.8364   0.5257           True

# Mean CV MAE Improvement: 0.19%

# Results saved successfully.