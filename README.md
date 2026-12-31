# Electricity Price Forecasting and Battery Optimization

This project combines electricity price forecasting and optimization to
evaluate a battery energy storage trading strategy in the Netherlands.

It uses historical day-ahead electricity prices, load forecasts, and wind
and solar forecasts from the ENTSO-E Transparency Platform.

## Live Demo | 在线演示

[Launch Interactive Dashboard | 访问在线演示](https://electricity-trading.lemonsmoke-c5ec4426.germanywestcentral.azurecontainerapps.io)

The interactive dashboard supports both English and Chinese.

- Project Overview
- Electricity Price Forecasting
- Interactive Battery Dispatch Optimization
- Trading Backtesting
- Performance & Risk Analysis

**Deployment:** Docker, Azure Container Registry,
Azure Container Apps.

**Optimization Solver:** HiGHS (open-source MILP solver).

**Note:** The application may take a short time to start
after a period of inactivity.

支持中英文切换，提供电价预测、储能调度优化、
交易回测及收益与风险分析功能。


# Electricity Price Forecasting and Battery Optimization

This project combines electricity price forecasting and optimization to
evaluate a battery energy storage trading strategy in the Netherlands.

It uses historical day-ahead electricity prices, load forecasts, and wind
and solar forecasts from the ENTSO-E Transparency Platform.

## Project Workflow

1. **Data preparation**  
   Collect, clean, merge, and analyze electricity market data.

2. **Feature engineering**  
   Create time, lagged price, rolling statistic, and supply-demand features.

3. **Price forecasting**  
   Compare baseline, machine learning, and statistical models. Optimize
   selected models using time-series cross-validation.

4. **Battery optimization**  
   Use predicted electricity prices to optimize daily battery charging and
   discharging decisions.

5. **Backtesting**  
   Evaluate the decisions using actual electricity prices and compare their
   profitability with a perfect foresight benchmark.

## Forecasting Models

The project evaluates:

- **Baselines:** Daily Naive and Weekly Naive
- **Machine learning:** Linear Regression, Random Forest, XGBoost, and LightGBM
- **Statistical models:** SARIMA and SARIMAX

Data is split chronologically:

- **2022–2023:** Training
- **2024:** Validation
- **2025:** Final testing

For final testing, the training and validation data are combined to train
the models, which are then evaluated on the 2025 test set.

## Battery Optimization

The battery model determines when to charge and discharge to maximize
electricity trading profit, considering battery operating constraints and
degradation costs.

The annual backtest uses predicted prices to make daily decisions and actual
prices to calculate realized profit. A perfect foresight benchmark uses actual
prices to calculate the best result under the same model assumptions.

## Project Structure

```text
power/
├── data/
│   ├── raw/                    # Original data
│   ├── processed/              # Cleaned data and engineered features
│   └── split/                  # Training, validation, and test datasets
├── results/                    # Analysis, model, and backtesting results
├── scr/
│   ├── model_training/         # Model tuning, final training, and testing
│   ├── optimizer/              # Battery optimization model
│   ├── data_collection.py      # Download data from ENTSO-E
│   ├── covert_min_hour.py      # Convert 15-minute prices to hourly prices
│   ├── data_merging.py         # Combine monthly files
│   ├── data_processing.py      # Process and merge the datasets
│   ├── data_analysis.py        # Explore and visualize historical data
│   ├── feature_engineering.py  # Create forecasting features
│   ├── data_splitting.py       # Split data by year
│   ├── battery_annual_backtesting.py
│   ├── battery_backtesting_analysis.py
│   └── main.py
├── .gitignore
├── requirement.txt
└── README.md
```

## Installation

Install the required Python packages:

```bash
pip install -r requirement.txt
```

To download data from ENTSO-E, create a `.env` file in the project root:

```text
ENTSOE_API_KEY=your_api_key_here
```

The battery optimization module supports two MILP solvers: Gurobi for historical backtesting and HiGHS for interactive optimization in the web application. Gurobi requires a suitable license, while HiGHS is open-source and does not require a commercial license.

Both solvers were validated across 20 representative test cases, achieving equivalent optimal objective values within numerical tolerance.

## Results

The project saves forecasting performance, battery dispatch decisions,
backtesting metrics, and visualizations in the `results/` folder.

Forecasting models are evaluated using MAE, RMSE, and R². Battery performance
is evaluated using metrics such as realized profit, opportunity loss, and
profit capture ratio.

## Project Workflow

1. **Data preparation**  
   Collect, clean, merge, and analyze electricity market data.

2. **Feature engineering**  
   Create time, lagged price, rolling statistic, and supply-demand features.

3. **Price forecasting**  
   Compare baseline, machine learning, and statistical models. Optimize
   selected models using time-series cross-validation.

4. **Battery optimization**  
   Use predicted electricity prices to optimize daily battery charging and
   discharging decisions.

5. **Backtesting**  
   Evaluate the decisions using actual electricity prices and compare their
   profitability with a perfect foresight benchmark.

## Forecasting Models

The project evaluates:

- **Baselines:** Daily Naive and Weekly Naive
- **Machine learning:** Linear Regression, Random Forest, XGBoost, and LightGBM
- **Statistical models:** SARIMA and SARIMAX

Data is split chronologically:

- **2022–2023:** Training
- **2024:** Validation
- **2025:** Final testing

For final testing, the training and validation data are combined to train
the models, which are then evaluated on the 2025 test set.

## Battery Optimization

The battery model determines when to charge and discharge to maximize
electricity trading profit, considering battery operating constraints and
degradation costs.

The annual backtest uses predicted prices to make daily decisions and actual
prices to calculate realized profit. A perfect foresight benchmark uses actual
prices to calculate the best result under the same model assumptions.

## Project Structure

```text
power/
├── data/
│   ├── raw/                    # Original data
│   ├── processed/              # Cleaned data and engineered features
│   └── split/                  # Training, validation, and test datasets
├── results/                    # Forecasting and backtesting results
├── scr/
│   ├── model_training/         # Model tuning, training, and testing
│   ├── optimizer/              # Gurobi and HiGHS optimization models
│   ├── data_collection.py
│   ├── covert_min_hour.py
│   ├── data_merging.py
│   ├── data_processing.py
│   ├── data_analysis.py
│   ├── feature_engineering.py
│   ├── data_splitting.py
│   ├── battery_annual_backtesting.py
│   ├── battery_backtesting_analysis.py
│   └── main.py
├── dashboard/
│   ├── overview.py             # Project overview
│   ├── forecasting.py          # Forecasting analysis
│   ├── optimization.py         # Interactive battery optimization
│   ├── backtesting.py          # Trading backtesting
│   ├── performance.py          # Performance and risk analysis
│   ├── translations.py         # English and Chinese translations
│   └── styles.py               # Dashboard styling
├── .streamlit/
│   └── config.toml
├── app.py                      # Streamlit application entry point
├── Dockerfile
├── .dockerignore
├── .gitignore
├── requirements.txt
├── requirements-dashboard.txt
└── README.md
```

## Installation

### Full Research Environment

Install the required Python packages:

```bash
pip install -r requirements.txt
```

To download data from ENTSO-E, create a `.env` file
in the project root:

```text
ENTSOE_API_KEY=your_api_key_here
```

### Run the Interactive Dashboard

Install the dashboard dependencies:

```bash
pip install -r requirements-dashboard.txt
```

Launch the Streamlit application:

```bash
streamlit run app.py
```

The dashboard supports both English and Chinese.

### Optimization Solvers

The battery optimization module supports two MILP solvers:
Gurobi for historical backtesting and HiGHS for interactive
optimization in the web application.

Gurobi requires a suitable license, while HiGHS is
open-source and does not require a commercial license.

Both solvers were validated across 20 representative
test cases, achieving equivalent optimal objective
values within numerical tolerance.

## Results

The project saves forecasting performance, battery dispatch decisions,
backtesting metrics, and visualizations in the `results/` folder.

Forecasting models are evaluated using MAE, RMSE, and R². Battery performance
is evaluated using metrics such as realized profit, opportunity loss, and
profit capture ratio.

### Key Results

| Metric | Result |
|---|---:|
| Forecasting methods evaluated | 8 |
| Independent test period | 2025 |
| Historical optimization runs | 3,285 |
| Best forecasting MAE (SARIMAX) | 18.10 EUR/MWh |
| MAE reduction vs. Daily Naive | 24.37% |
| Best annual simulated net profit | €2.64 million |
| Profit improvement vs. Daily Naive | 12.20% |
| Highest profit capture ratio | 90.68% |
| Lowest maximum drawdown (Random Forest) | €1,111.03 |
| Highest profitable days ratio (Random Forest) | 98.08% |

SARIMAX achieved the highest annual simulated net profit,
while Random Forest demonstrated the lowest maximum
drawdown and the highest proportion of profitable days.

All economic results are based on historical simulations
rather than live trading. Capital investment, financing
costs, and additional market participation costs are excluded.

## Technology Stack

- **Programming:** Python
- **Data Processing:** Pandas, NumPy
- **Machine Learning:** Scikit-learn, XGBoost, LightGBM
- **Time-Series Forecasting:** Statsmodels
- **Hyperparameter Optimization:** Optuna
- **Mathematical Optimization:** Gurobi, HiGHS, MILP
- **Data Visualization:** Matplotlib, Seaborn, Plotly
- **Web Application:** Streamlit
- **Containerization:** Docker
- **Cloud Deployment:** Azure Container Registry,
  Azure Container Apps
- **Data Source:** ENTSO-E Transparency Platform