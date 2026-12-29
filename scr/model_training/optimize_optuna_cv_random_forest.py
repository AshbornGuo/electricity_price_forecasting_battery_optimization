import os
import time
import json
import optuna
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

def cv_random_forest():
    
    ### Experiment settings

    RANDOM_STATE = 42
    N_TRIALS = 200

    RESULT_DIR = "results/optimization/random_forest_cv"

    os.makedirs(RESULT_DIR, exist_ok=True)



    ### Load development data (2022-2024)


    train_df = pd.read_csv(
        "data/split/train.csv",
        index_col=0
    )

    val_df = pd.read_csv(
        "data/split/validation.csv",
        index_col=0
    )

    train_df.index = pd.to_datetime(
        train_df.index, utc=True
    )

    val_df.index = pd.to_datetime(
        val_df.index, utc=True
    )

    # Combine training and validation datasets
    df = pd.concat([train_df, val_df]).sort_index()

    assert df.index.is_unique

    local_time = df.index.tz_convert(
        "Europe/Amsterdam"
    )

    assert local_time.year.max() == 2024
    assert local_time.year.min() == 2022

    print("Development dataset:", df.shape)



    ### Define expanding window splits


    fold_dates = [
        ("2023-01-01", "2023-07-01"),
        ("2023-07-01", "2024-01-01"),
        ("2024-01-01", "2024-07-01"),
        ("2024-07-01", "2025-01-01")
    ]

    folds = []

    for fold_id, (val_start, val_end) in enumerate(
        fold_dates, start=1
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

        folds.append((fold_train, fold_val))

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



    ### Prepare data for each fold


    prepared_folds = []

    for fold_id, (fold_train, fold_val) in enumerate(
        folds, start=1
    ):

        X_train = fold_train.drop(columns=["price"])
        y_train = fold_train["price"]

        X_val = fold_val.drop(columns=["price"])
        y_val = fold_val["price"]

        # Fit imputer only on the current training fold
        imputer = SimpleImputer(strategy="median")

        X_train_imputed = imputer.fit_transform(
            X_train
        )

        X_val_imputed = imputer.transform(
            X_val
        )

        # Use the same evaluation mask as before
        valid_mask = (
            y_val.notna()
            & fold_val["price_lag_24"].notna()
            & fold_val["price_lag_168"].notna()
        )

        prepared_folds.append({
            "fold_id": fold_id,
            "X_train": X_train_imputed,
            "y_train": y_train.to_numpy(),
            "X_val": X_val_imputed,
            "y_val": y_val.to_numpy(),
            "valid_mask": valid_mask.to_numpy()
        })

        print(
            f"Fold {fold_id} evaluation samples:",
            valid_mask.sum()
        )


    ### Define cross-validation function


    def evaluate_cv(params):

        fold_results = []

        for fold in prepared_folds:

            model = RandomForestRegressor(
                **params,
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



    ### Evaluate default Random Forest


    default_params = {
        "n_estimators": 100,
        "max_depth": None,
        "min_samples_split": 2,
        "min_samples_leaf": 1,
        "max_features": 1.0,
        "max_samples": 1.0
    }

    print("\nEvaluating default Random Forest...")

    baseline_start = time.perf_counter()

    default_cv_results = evaluate_cv(
        default_params
    )

    baseline_time = (
        time.perf_counter() - baseline_start
    )

    print("\nDefault Random Forest CV Results:")
    print(default_cv_results.round(4))

    default_mean_mae = default_cv_results["MAE"].mean()

    print(
        f"\nDefault Mean CV MAE: "
        f"{default_mean_mae:.4f}"
    )

    print(
        f"Time for one 4-fold evaluation: "
        f"{baseline_time:.2f} seconds"
    )

    print(
        f"Estimated optimization time "
        f"(rough estimate): "
        f"{baseline_time * N_TRIALS / 3600:.2f} hours"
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
                100, 500, step=50
            ),

            "max_depth": trial.suggest_categorical(
                "max_depth",
                [5, 10, 15, 20, 25, 30, None]
            ),

            "min_samples_split": trial.suggest_int(
                "min_samples_split",
                2, 20
            ),

            "min_samples_leaf": trial.suggest_int(
                "min_samples_leaf",
                1, 10
            ),

            "max_features": trial.suggest_float(
                "max_features",
                0.3, 1.0
            ),

            "max_samples": trial.suggest_float(
                "max_samples",
                0.6, 1.0
            )
        }

        cv_results = evaluate_cv(params)

        # Calculate mean validation metrics
        mean_mae = cv_results["MAE"].mean()
        mean_rmse = cv_results["RMSE"].mean()
        mean_r2 = cv_results["R2"].mean()

        std_mae = cv_results["MAE"].std(ddof=0)

        # Store additional information
        trial.set_user_attr(
            "mean_rmse", float(mean_rmse)
        )

        trial.set_user_attr(
            "mean_r2", float(mean_r2)
        )

        trial.set_user_attr(
            "std_mae", float(std_mae)
        )

        for _, row in cv_results.iterrows():

            fold_id = int(row["Fold"])

            trial.set_user_attr(
                f"fold_{fold_id}_mae",
                float(row["MAE"])
            )

        # Optimization objective
        return float(mean_mae)



    ### Create persistent Optuna study


    sampler = optuna.samplers.TPESampler(
        seed=RANDOM_STATE
    )

    study = optuna.create_study(
        study_name="random_forest_4fold_cv_v1",
        direction="minimize",
        sampler=sampler,
        storage=f"sqlite:///{RESULT_DIR}/optuna_study.db",
        load_if_exists=True
    )



    ### Add initial parameter configurations


    if len(study.trials) == 0:

        # Original default configuration
        study.enqueue_trial(default_params)

        # Best parameters from previous optimization
        previous_params_path = (
            "results/optimization/"
            "random_forest_best_params.json"
        )

        if os.path.exists(previous_params_path):

            with open(previous_params_path, "r") as f:
                previous_best_params = json.load(f)

            study.enqueue_trial(
                previous_best_params,
                skip_if_exists=True
            )

            print(
                "\nPrevious best parameters "
                "added as an initial candidate."
            )


    ### Run or resume optimization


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

    print("\nCompleted trials:", completed_trials)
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
        f"Current session optimization time: "
        f"{optimization_time / 3600:.2f} hours"
    )

    print("Best Mean CV MAE:", study.best_value)
    print("Best parameters:", study.best_params)


    ### Evaluate best parameters


    best_cv_results = evaluate_cv(
        study.best_params
    )

    print("\nOptimized Random Forest CV Results:")
    print(best_cv_results.round(4))



    ### Compare before and after optimization


    comparison_df = pd.DataFrame([
        {
            "Model": "Random Forest Default",

            "Mean_MAE":
                default_cv_results["MAE"].mean(),

            "Std_MAE":
                default_cv_results["MAE"].std(ddof=0),

            "Mean_RMSE":
                default_cv_results["RMSE"].mean(),

            "Mean_R2":
                default_cv_results["R2"].mean()
        },
        {
            "Model": "Random Forest Optimized",

            "Mean_MAE":
                best_cv_results["MAE"].mean(),

            "Std_MAE":
                best_cv_results["MAE"].std(ddof=0),

            "Mean_RMSE":
                best_cv_results["RMSE"].mean(),

            "Mean_R2":
                best_cv_results["R2"].mean()
        }
    ])

    print("\nBefore vs After Optimization:")
    print(comparison_df.round(4))

    improvement = (
        (
            default_cv_results["MAE"].mean()
            - best_cv_results["MAE"].mean()
        )
        / default_cv_results["MAE"].mean()
        * 100
    )

    print(
        f"\nMean CV MAE Improvement: "
        f"{improvement:.2f}%"
    )



    ### Save optimization results


    best_cv_results.to_csv(
        f"{RESULT_DIR}/optimized_cv_results.csv",
        index=False
    )

    comparison_df.to_csv(
        f"{RESULT_DIR}/comparison.csv",
        index=False
    )

    study.trials_dataframe().to_csv(
        f"{RESULT_DIR}/trials.csv",
        index=False
    )

    with open(
        f"{RESULT_DIR}/best_params.json",
        "w"
    ) as f:

        json.dump(
            study.best_params,
            f,
            indent=4
        )



    ### Plot optimization history


    completed = [
        trial
        for trial in study.trials
        if trial.state
        == optuna.trial.TrialState.COMPLETE
    ]

    trial_numbers = [
        trial.number + 1
        for trial in completed
    ]

    trial_values = [
        trial.value
        for trial in completed
    ]

    best_values = np.minimum.accumulate(
        trial_values
    )

    plt.figure(figsize=(10, 5))

    plt.scatter(
        trial_numbers,
        trial_values,
        label="Trial Mean CV MAE",
        alpha=0.6
    )

    plt.plot(
        trial_numbers,
        best_values,
        label="Best Mean CV MAE So Far",
        linewidth=2
    )

    plt.axhline(
        y=default_mean_mae,
        linestyle="--",
        label="Default Random Forest"
    )

    plt.xlabel("Trial")
    plt.ylabel("Mean CV MAE (EUR/MWh)")

    plt.title(
        "Random Forest Hyperparameter Optimization "
        "(4-Fold CV)"
    )

    plt.legend()
    plt.tight_layout()

    plt.savefig(
        f"{RESULT_DIR}/optimization_history.png",
        dpi=300
    )

    plt.show()


    ### Plot performance across folds

    x = np.arange(len(default_cv_results))
    width = 0.35

    plt.figure(figsize=(10, 5))

    plt.bar(
        x - width / 2,
        default_cv_results["MAE"],
        width,
        label="Default Random Forest"
    )

    plt.bar(
        x + width / 2,
        best_cv_results["MAE"],
        width,
        label="Optimized Random Forest"
    )

    plt.xticks(
        x,
        ["Fold 1", "Fold 2", "Fold 3", "Fold 4"]
    )

    plt.xlabel("Validation Fold")
    plt.ylabel("MAE (EUR/MWh)")

    plt.title(
        "Random Forest Performance Across Folds"
    )

    plt.legend()
    plt.tight_layout()

    plt.savefig(
        f"{RESULT_DIR}/fold_comparison.png",
        dpi=300
    )

    plt.show()


if __name__ == "__main__":
    cv_random_forest()

## result
# Current session optimization time: 0.11 hours
# Best Mean CV MAE: 25.422719493418967
# Best parameters: {'n_estimators': 100, 'max_depth': None, 'min_samples_split': 4, 'min_samples_leaf': 8, 'max_features': 0.4171815799176589, 'max_samples': 0.7725928914162525}

# Optimized Random Forest CV Results:
#    Fold      MAE     RMSE      R2
# 0     1  32.9372  39.6266  0.3091
# 1     2  22.4429  32.9338  0.5406
# 2     3  22.3381  31.4017  0.2745
# 3     4  23.9726  38.4580  0.5508

# Before vs After Optimization:
#                      Model  Mean_MAE  Std_MAE  Mean_RMSE  Mean_R2
# 0    Random Forest Default   27.3011   5.7560    37.9736   0.3476
# 1  Random Forest Optimized   25.4227   4.3865    35.6050   0.4187

# Mean CV MAE Improvement: 6.88%