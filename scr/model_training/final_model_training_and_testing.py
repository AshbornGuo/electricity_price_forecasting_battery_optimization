import json
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor
from statsmodels.tsa.statespace.sarimax import SARIMAX

"""
Final Model Training and Independent Testing

This module trains and evaluates eight forecasting methods
for day-ahead electricity price prediction using previously
optimized hyperparameters where applicable.

Training period: 2022-2024
Independent testing period: 2025

Forecasting methods:
    - Baseline: Daily Naive, Weekly Naive
    - Machine Learning: Linear Regression, Random Forest,
      XGBoost, LightGBM
    - Statistical Models: SARIMA, SARIMAX

Evaluation methodology:
    - Retrain models using the combined training and validation data.
    - Perform daily rolling forecasts for SARIMA and SARIMAX
      with state updates but without parameter refitting.
    - Use a common evaluation mask to ensure fair model comparison.

Evaluation metrics:
    - Mean Absolute Error (MAE)
    - Root Mean Squared Error (RMSE)
    - Coefficient of Determination (R2)
    - MAE improvement relative to the Daily Naive baseline
    - Model training and prediction time

Outputs:
    - Trained models and preprocessors
    - Hourly electricity price predictions
    - Model performance comparison
    - Monthly forecasting error analysis
    - Prediction and performance visualizations

The forecasting results are used as inputs for subsequent
battery storage optimization and trading backtesting.
"""



SEED = 42
MAX_ITER = 100
TZ = 'Europe/Amsterdam'
ROOT = Path('results/final_testing')
OPT = Path('results/optimization')
MODELS = ROOT / 'models'
CHECKPOINT = ROOT / 'checkpoints'
EXOG = ['load_forecast', 'solar_forecast', 'wind_offshore_forecast', 'wind_onshore_forecast']
NAMES = ['Daily Naive', 'Weekly Naive', 'Linear Regression', 'Random Forest', 'XGBoost', 'LightGBM', 'SARIMA', 'SARIMAX']


def read_data(name):
    df = pd.read_csv(f'data/split/{name}.csv', index_col=0)
    df.index = pd.to_datetime(df.index, utc=True)
    df = df.sort_index()
    assert df.index.is_unique
    assert df.index.equals(pd.date_range(df.index[0], df.index[-1], freq='h'))
    assert df['price'].notna().all()
    return df.asfreq('h')


def params(folder):
    with open(OPT / folder / 'best_params.json', encoding='utf-8') as f:
        return json.load(f)


def metrics(y, pred):
    return dict(MAE=mean_absolute_error(y, pred),
                RMSE=np.sqrt(mean_squared_error(y, pred)),
                R2=r2_score(y, pred))


def fit_ml(name, X_train, y_train, X_test):
    if name == 'Linear Regression':
        model = Pipeline([('imputer', SimpleImputer(strategy='median')), ('model', LinearRegression())])
    elif name == 'Random Forest':
        model = Pipeline([('imputer', SimpleImputer(strategy='median')), ('model', RandomForestRegressor(**params('random_forest_cv'), random_state=SEED, n_jobs=-1))])
    elif name == 'XGBoost':
        model = XGBRegressor(**params('xgboost_cv'), objective='reg:squarederror', random_state=SEED, n_jobs=-1)
    else:
        model = LGBMRegressor(**params('lightgbm_cv'), subsample_freq=1, random_state=SEED, n_jobs=-1, verbosity=-1)
    start = time.perf_counter()
    model.fit(X_train, y_train)
    fit_time = time.perf_counter() - start
    start = time.perf_counter()
    pred = pd.Series(model.predict(X_test), index=X_test.index)
    pred_time = time.perf_counter() - start
    joblib.dump({'model': model, 'feature_columns': list(X_train.columns)}, MODELS / f'{slug(name)}.joblib')
    return pred, fit_time, pred_time, None


def slug(name):
    return name.lower().replace(' ', '_')


def fit_ts(name, train, test):
    y_train, y_test = train['price'], test['price']
    p = params(slug(name) + '_cv')
    prep = None
    X_train = X_test = None
    if name == 'SARIMAX':
        prep = Pipeline([('imputer', SimpleImputer(strategy='median')), ('scaler', StandardScaler())])
        X_train = pd.DataFrame(prep.fit_transform(train[EXOG]), index=train.index, columns=EXOG)
        X_test = pd.DataFrame(prep.transform(test[EXOG]), index=test.index, columns=EXOG)
    start = time.perf_counter()
    fitted = SARIMAX(y_train, exog=X_train, order=tuple(p['order']),
                     seasonal_order=tuple(p['seasonal_order']), trend='c',
                     enforce_stationarity=True, enforce_invertibility=True).fit(disp=False, maxiter=MAX_ITER)
    fit_time = time.perf_counter() - start
    converged = bool(fitted.mle_retvals.get('converged', False))
    print(f'{name}: converged={converged}', flush=True)
    # Save the original fitted model, before any test observations update its state.
    fitted.save(str(MODELS / f'{slug(name)}.pkl'))
    if prep is not None:
        joblib.dump({'preprocessor': prep, 'feature_columns': EXOG}, MODELS / 'sarimax_preprocessor.joblib')
    start = time.perf_counter()
    current = fitted
    predictions = []
    for i, (_, actual_day) in enumerate(y_test.groupby(y_test.index.tz_convert(TZ).date), 1):
        kwargs = {} if X_test is None else {'exog': X_test.loc[actual_day.index]}
        forecast = current.forecast(steps=len(actual_day), **kwargs)
        predictions.append(pd.Series(np.asarray(forecast), index=actual_day.index))
        # Update only after forecasting the entire delivery day; no parameter refit.
        current = current.extend(actual_day, **kwargs)
        if i % 30 == 0:
            print(f'{name}: {i} days predicted', flush=True)
    return pd.concat(predictions), fit_time, time.perf_counter() - start, converged


def atomic_csv(df, path, index=True):
    tmp = path.with_suffix('.tmp')
    df.to_csv(tmp, index=index)
    tmp.replace(path)


def trainning_testing():
    for directory in (ROOT, MODELS, CHECKPOINT):
        directory.mkdir(parents=True, exist_ok=True)
    train = pd.concat([read_data('train'), read_data('validation')]).sort_index()
    test = read_data('test')
    assert len(train) == 26304 and len(test) == 8760
    assert set(train.index.tz_convert(TZ).year) == {2022, 2023, 2024}
    assert set(test.index.tz_convert(TZ).year) == {2025}
    assert train.index[-1] + pd.Timedelta(hours=1) == test.index[0]
    assert train.index.is_unique
    train = train.asfreq('h')
    X_train, y_train = train.drop(columns='price'), train['price']
    X_test, y_test = test[X_train.columns], test['price']
    mask = y_test.notna() & test['price_lag_24'].notna() & test['price_lag_168'].notna()
    print(f'Train: {len(train)}, Test: {len(test)}, Common evaluation: {mask.sum()}')
    predictions = pd.DataFrame({'Actual': y_test, 'Common_Evaluation': mask})
    results, full_results = [], []
    for name in NAMES:
        key = slug(name)
        cp = CHECKPOINT / f'{key}.csv'
        meta = CHECKPOINT / f'{key}.json'
        if cp.exists() and meta.exists():
            saved = pd.read_csv(cp, index_col=0)
            saved.index = pd.to_datetime(saved.index, utc=True)
            pred = saved['Prediction']
            info = json.loads(meta.read_text())
            print(f'Resuming: {name}')
        else:
            print(f'Running: {name}', flush=True)
            if name in ('Daily Naive', 'Weekly Naive'):
                pred = test['price_lag_24'].fillna(test['price_lag_168']) if name == 'Daily Naive' else test['price_lag_168'].copy()
                fit_time = pred_time = 0.0
                converged = None
            elif name in ('SARIMA', 'SARIMAX'):
                pred, fit_time, pred_time, converged = fit_ts(name, train, test)
            else:
                pred, fit_time, pred_time, converged = fit_ml(name, X_train, y_train, X_test)
            info = dict(Fit_Time_Seconds=fit_time, Prediction_Time_Seconds=pred_time, Converged=converged)
            assert pred.index.equals(test.index) and np.isfinite(pred).all()
            atomic_csv(pred.rename('Prediction').to_frame(), cp)
            tmp = meta.with_suffix('.tmp')
            tmp.write_text(json.dumps(info, indent=2))
            tmp.replace(meta)
        assert pred.index.equals(test.index) and np.isfinite(pred).all()
        predictions[name] = pred
        results.append(dict(Model=name, **metrics(y_test[mask], pred[mask]), **info, Evaluation_Samples=int(mask.sum())))
        full_results.append(dict(Model=name, **metrics(y_test, pred), **info, Evaluation_Samples=len(test)))
        atomic_csv(predictions, ROOT / 'test_predictions.csv')
        for rows, filename in [(results, 'test_results.csv'), (full_results, 'test_results_full.csv')]:
            table = pd.DataFrame(rows)
            baseline = table.loc[table.Model == 'Daily Naive', 'MAE'].iloc[0]
            table['MAE_Improvement_Percent'] = (baseline - table.MAE) / baseline * 100
            atomic_csv(table, ROOT / filename, index=False)
        print(pd.DataFrame(results).tail(1).to_string(index=False), flush=True)
    table = pd.read_csv(ROOT / 'test_results.csv')
    print(table.round(4).to_string(index=False))
    for metric in ['MAE', 'RMSE', 'R2']:
        fig, ax = plt.subplots(figsize=(12, 5))
        ax.bar(table.Model, table[metric])
        ax.set_ylabel(metric if metric == 'R2' else f'{metric} (EUR/MWh)')
        ax.set_title(f'2025 Independent Test - {metric}')
        ax.tick_params(axis='x', rotation=30)
        fig.tight_layout()
        fig.savefig(ROOT / f'{metric.lower()}_comparison.png', dpi=200)
        plt.close(fig)
    errors = predictions.loc[mask, NAMES].sub(y_test[mask], axis=0).abs()
    monthly = errors.groupby(errors.index.tz_convert(TZ).strftime('%Y-%m')).mean()
    monthly.to_csv(ROOT / 'monthly_mae.csv')
    ax = monthly.plot(figsize=(13, 6), marker='o')
    ax.set_ylabel('MAE (EUR/MWh)')
    ax.set_title('2025 Monthly MAE')
    ax.figure.tight_layout()
    ax.figure.savefig(ROOT / 'monthly_mae.png', dpi=200)
    plt.close(ax.figure)
    first_week = predictions[['Actual'] + NAMES].iloc[:168].copy()
    first_week.index = first_week.index.tz_convert(TZ)
    for name in NAMES:
        ax = first_week[['Actual', name]].plot(figsize=(12, 4))
        ax.set_ylabel('Price (EUR/MWh)')
        ax.set_title(f'2025 First Week - {name}')
        ax.figure.tight_layout()
        ax.figure.savefig(ROOT / f'first_week_{slug(name)}.png', dpi=200)
        plt.close(ax.figure)
    print(f'All results saved to {ROOT}')



if __name__ == '__main__':
    trainning_testing()


# ####
#   Model       MAE      RMSE       R2  Fit_Time_Seconds  Prediction_Time_Seconds Converged  Evaluation_Samples
# SARIMAX 18.103497 27.875875 0.686107        827.546015                 7.173645      True                8759
#             Model     MAE    RMSE     R2  Fit_Time_Seconds  Prediction_Time_Seconds Converged  Evaluation_Samples  MAE_Improvement_Percent
#       Daily Naive 23.9357 37.2224 0.4403            0.0000                   0.0000       NaN                8759                   0.0000
#      Weekly Naive 30.1096 45.6473 0.1583            0.0000                   0.0000       NaN                8759                 -25.7936
# Linear Regression 22.0346 29.9496 0.6377            0.0769                   0.0035       NaN                8759                   7.9426
#     Random Forest 18.4865 28.4125 0.6739            0.9823                   0.0430       NaN                8759                  22.7662
#           XGBoost 18.8717 28.8232 0.6644            1.0095                   0.0037       NaN                8759                  21.1566
#          LightGBM 18.6610 28.6490 0.6685            0.1939                   0.0081       NaN                8759                  22.0368
#            SARIMA 20.2143 30.8991 0.6143          163.1007                   2.6412      True                8759                  15.5476
#           SARIMAX 18.1035 27.8759 0.6861          827.5460                   7.1736      True                8759                  24.3662
# All results saved to results\final_testing