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