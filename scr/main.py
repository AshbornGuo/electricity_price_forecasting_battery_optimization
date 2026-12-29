from data_collection import collect_data
from covert_min_hour import covert_m_h
from data_merging import collect_merge
from data_processing import processing
from data_analysis import raw_analysis
from data_splitting import splitting
from feature_engineering import features
from model_training.optimize_optuna_cv_lightgbm import cv_lightgbm
from model_training.optimize_optuna_cv_random_forest import cv_random_forest
from model_training.optimize_optuna_cv_xgboost import cv_xgboost
from model_training.optimize_grid_search_sarima import grid_sarima
from model_training.optimize_grid_search_sarimax import grid_sarimax
from model_training.final_model_training_and_testing import trainning_testing
from battery_annual_backtesting import annual_backtest
from battery_backtesting_analysis import analysis

def load_data():
    collect_data()              # load data from 2022 to 2025

def preprocess_data():
    covert_m_h()                # Covert data fomat from 15min to 1 hour in 2025 10,11,12
    collect_merge()             # Merge all 4 year into one csv  
    processing()                # Merge prices, load, and renewable into one csv   

def raw_data_analysis():
    raw_analysis()              # analyze raw data

def feature_engineering():
    features()

def data_split():               # Split the feature dataset into training, validation, and test sets
    splitting()

def optimize_lightgbm():        # LightGBM hyperparameter optimization with expanding-window CV
    cv_lightgbm()

def optimize_random_forest():   # Random forest hyperparameter optimization with expanding-window CV
    cv_random_forest()

def optimize_xgboost():         # XGBoost hyperparameter optimization with expanding-window CV
    cv_xgboost()

def optimize_sarima():          # SARIMA hyperparameter optimization with expanding-window CV
    grid_sarima()

def optimize_sarimax():         # SARIMAX hyperparameter optimization with expanding-window CV
    grid_sarimax()

def model_training():           # Final model training and independent testing
    trainning_testing()

def backtest():                 # Backtest of 2025
    annual_backtest()

def backtest_analysis():        # Anlyze the backtest result of 2025
    analysis()

def main():
    load_data()
    preprocess_data()
    raw_data_analysis()
    feature_engineering()
    data_split()
    optimize_lightgbm()
    optimize_random_forest()
    optimize_xgboost()
    optimize_sarima()
    optimize_sarimax()
    model_training()
    backtest()
    analysis()



if __name__ == "__main__":
    main()