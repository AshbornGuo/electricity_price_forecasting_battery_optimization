"""
Dashboard Translations

Centralized translation management for the bilingual
electricity trading and battery optimization dashboard.
"""

import streamlit as st


TRANSLATIONS = {
    "en": {
        "app_title": "Electricity Trading & Battery Optimization",
        "sidebar_title": "⚡ Energy Trading",
        "framework": "Predict-then-Optimize Framework",

        # Navigation
        "overview": "Project Overview",
        "forecasting": "Price Forecasting",
        "optimization": "Battery Optimization",
        "backtesting": "Trading Backtesting",
        "performance": "Performance Analysis",

        # Project information
        "project_information": "Project Information",
        "market": "Market",
        "netherlands": "Netherlands",
        "dataset": "Dataset",
        "test_period": "Test Period",
        "optimization_method": "Optimization",

        # Developer information
        "about_developer": "About the Developer",
        "developer_name": "Jialiang Guo",
        "developer_title": "AI & Optimisation Engineer",
        "github": "GitHub Repository",
        "linkedin": "LinkedIn Profile",
        "download_cv": "Download CV (PDF)",
        "version": "Version"
    },

    "zh": {
        "app_title": "电力交易与电池储能优化",
        "sidebar_title": "⚡ 电力交易",
        "framework": "先预测、后优化框架",

        # Navigation
        "overview": "项目概览",
        "forecasting": "电价预测",
        "optimization": "电池储能优化",
        "backtesting": "交易回测",
        "performance": "收益与风险分析",

        # Project information
        "project_information": "项目信息",
        "market": "电力市场",
        "netherlands": "荷兰",
        "dataset": "数据范围",
        "test_period": "测试年份",
        "optimization_method": "优化方法",

        # Developer information
        "about_developer": "关于开发者",
        "developer_name": "Jialiang Guo",
        "developer_title": "人工智能与优化算法工程师",
        "github": "GitHub 项目仓库",
        "linkedin": "LinkedIn 个人主页",
        "download_cv": "下载个人简历 (PDF)",
        "version": "版本"
    }
}


def get_language():
    """Return the currently selected language."""

    return st.session_state.get("language", "en")


def t(key):
    """Return the translated text for a given key."""

    language = get_language()

    return TRANSLATIONS[language].get(
        key,
        TRANSLATIONS["en"].get(key, key)
    )

# Project overview translations
TRANSLATIONS["en"].update({
    "overview_caption": "Netherlands | Day-ahead Market | 2022–2025",

    "overview_description": (
        "An end-to-end predict-then-optimize framework combining "
        "electricity price forecasting, mathematical optimization, "
        "and historical trading simulation to support battery "
        "energy storage operations."
    ),

    "key_results": "Key Results",
    "best_annual_profit": "Best Annual Simulated Profit",
    "profit_capture_ratio": "Profit Capture Ratio",
    "best_forecast_mae": "Best Forecast MAE",
    "forecasting_methods": "Forecasting Methods",
    "vs_daily_naive": "vs Daily Naive",
    "error": "error",

    "results_caption": (
        "Results are based on historical simulations "
        "using the independent 2025 test dataset."
    ),

    "system_architecture": "System Architecture",
    "data_collection": "Data Collection",
    "data_processing": "Data Processing",
    "feature_engineering": "Feature Engineering",
    "ml_statistical_models": "ML & Statistical Models",

    "project_methodology": "Project Methodology",

    "data_forecasting_methodology": """
        **Data & Forecasting**

        - Dutch electricity market data from ENTSO-E
        - Hourly electricity price forecasting
        - Load, wind and solar generation forecasts
        - Eight forecasting methods
        - Expanding-window cross-validation
        - Hyperparameter optimization
    """,

    "optimization_backtesting_methodology": """
        **Optimization & Backtesting**

        - Mixed-integer linear programming
        - Optimal battery charging and discharging
        - Battery efficiency and degradation costs
        - Daily trading simulation
        - Perfect Foresight benchmark
        - Economic performance and risk analysis
    """,

    "annual_trading_performance": "Annual Trading Performance",
    "theoretical_benchmark": "Theoretical Benchmark",
    "forecast_based_strategy": "Forecast-based Strategy",
    "annual_net_profit_million": "Annual Net Profit (Million EUR)",
    "forecasting_method": "Forecasting Method",
    "strategy_category": "Strategy Category",

    "perfect_foresight_caption": (
        "Perfect Foresight represents a theoretical upper bound "
        "under the same battery operating constraints. "
        "Simulated profits exclude capital investment, financing "
        "and additional market participation costs."
    ),

    "technology_stack": "Technology Stack"
})


TRANSLATIONS["zh"].update({
    "overview_caption": "荷兰 | 日前电力市场 | 2022–2025",

    "overview_description": (
        "本项目构建了一个端到端的先预测、后优化框架，"
        "结合电价预测、数学优化与历史交易回测，"
        "为电池储能系统的运行调度和电力交易决策提供支持。"
    ),

    "key_results": "核心成果",
    "best_annual_profit": "最佳年度模拟收益",
    "profit_capture_ratio": "收益捕获率",
    "best_forecast_mae": "最低预测平均绝对误差",
    "forecasting_methods": "预测方法数量",
    "vs_daily_naive": "相比日基准预测",
    "error": "预测误差",

    "results_caption": (
        "以上结果基于独立的2025年测试数据集进行历史模拟获得。"
    ),

    "system_architecture": "系统架构",
    "data_collection": "数据采集",
    "data_processing": "数据处理",
    "feature_engineering": "特征工程",
    "ml_statistical_models": "机器学习与统计模型",

    "project_methodology": "项目方法",

    "data_forecasting_methodology": """
        **数据处理与电价预测**

        - 基于 ENTSO-E 的荷兰电力市场数据
        - 小时级电价预测
        - 电力负荷、风电及光伏发电预测数据
        - 八种电价预测方法
        - 扩展窗口时间序列交叉验证
        - 模型超参数优化
    """,

    "optimization_backtesting_methodology": """
        **储能优化与交易回测**

        - 混合整数线性规划（MILP）
        - 电池最优充放电调度
        - 电池充放电效率与损耗成本
        - 逐日电力交易模拟
        - 完美预知理论基准
        - 经济收益与风险分析
    """,

    "annual_trading_performance": "年度交易收益表现",
    "theoretical_benchmark": "理论收益基准",
    "forecast_based_strategy": "基于预测的交易策略",
    "annual_net_profit_million": "年度净收益（百万欧元）",
    "forecasting_method": "预测方法",
    "strategy_category": "策略类别",

    "perfect_foresight_caption": (
        "完美预知（Perfect Foresight）表示在相同电池运行约束下，"
        "已知实际电价时能够获得的理论收益上限。"
        "模拟收益不包含初始资本投资、融资成本及其他市场参与费用。"
    ),

    "technology_stack": "技术栈"
})


# Forecasting model names
MODEL_NAMES = {
    "en": {
        "Daily Naive": "Daily Naive",
        "Weekly Naive": "Weekly Naive",
        "Linear Regression": "Linear Regression",
        "Random Forest": "Random Forest",
        "XGBoost": "XGBoost",
        "LightGBM": "LightGBM",
        "SARIMA": "SARIMA",
        "SARIMAX": "SARIMAX",
        "Perfect Foresight": "Perfect Foresight"
    },

    "zh": {
        "Daily Naive": "日基准预测",
        "Weekly Naive": "周基准预测",
        "Linear Regression": "线性回归",
        "Random Forest": "随机森林",
        "XGBoost": "XGBoost",
        "LightGBM": "LightGBM",
        "SARIMA": "SARIMA",
        "SARIMAX": "SARIMAX",
        "Perfect Foresight": "完美预知"
    }
}


def translate_model(model_name):
    """Return the localized display name of a forecasting model."""

    return MODEL_NAMES[get_language()].get(
        model_name,
        model_name
    )

# Electricity price forecasting translations
TRANSLATIONS["en"].update({

    "forecasting_title": "Electricity Price Forecasting",

    "forecasting_caption": (
        "Netherlands | Day-ahead Market | 2025 Independent Test"
    ),

    "forecasting_description": (
        "Compare baseline, machine learning, and statistical "
        "forecasting methods using an independent test dataset. "
        "Explore historical predictions and evaluate model "
        "performance across different time periods."
    ),

    "forecasting_performance": "Forecasting Performance",
    "best_model_by_mae": "Best Model by MAE",
    "best_mae": "Best MAE",
    "mae_improvement": "MAE Improvement",
    "evaluation_samples": "Evaluation Samples",

    "common_evaluation_caption": (
        "All models are compared using the same valid "
        "evaluation timestamps."
    ),

    "model_comparison": "Model Comparison",
    "evaluation_metric": "Evaluation Metric",
    "best_model": "Best Model",
    "other_models": "Other Models",
    "model": "Model",

    "mae_label": "MAE (EUR/MWh)",
    "rmse_label": "RMSE (EUR/MWh)",
    "r2_label": "R²",

    "detailed_performance_metrics": "Detailed Performance Metrics",
    "mae_improvement_percent": "MAE Improvement (%)",
    "training_time": "Training Time (s)",
    "prediction_time": "Prediction Time (s)",

    "interactive_forecasting": "Interactive Price Forecasting",

    "interactive_forecasting_description": (
        "Select forecasting methods and a historical date range "
        "to compare predicted electricity prices with actual "
        "market prices."
    ),

    "delivery_date_range": "Delivery Date Range",
    "delivery_time": "Delivery Time",
    "electricity_price": "Electricity Price (EUR/MWh)",
    "actual_price": "Actual",
    "selected_period_performance": "Selected Period Performance",

    "select_models_and_dates": (
        "Please select at least one forecasting method "
        "and a complete date range."
    ),

    "monthly_forecasting_performance": (
        "Monthly Forecasting Performance"
    ),

    "select_monthly_models": (
        "Select Models for Monthly Comparison"
    ),

    "month": "Month",

    "select_at_least_one_model": (
        "Please select at least one forecasting method."
    ),

    "forecasting_methodology": "Forecasting Methodology",
    "data_feature_engineering": "Data and Feature Engineering",

    "forecasting_data_details": """
- Data source: ENTSO-E Transparency Platform
- Electricity market: Netherlands
- Hourly day-ahead electricity prices
- Load, wind and solar generation forecasts
- Temporal and cyclical features
- Historical price lag features
- Rolling statistical features
    """,

    "model_training_optimization": (
        "Model Training and Hyperparameter Optimization"
    ),

    "forecasting_training_details": """
- Initial training period: 2022–2023
- Initial validation period: 2024
- Four-fold expanding-window cross-validation
- Optuna hyperparameter optimization for Random Forest, XGBoost and LightGBM
- Candidate order selection for SARIMA and SARIMAX
- Final model training period: 2022–2024
- Independent testing period: 2025
    """,

    "evaluation_methodology": "Evaluation Methodology",

    "forecasting_evaluation_details": """
- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)
- Coefficient of Determination (R²)
- MAE improvement relative to Daily Naive
- Common evaluation timestamps
- Daily rolling forecasts for SARIMA and SARIMAX without parameter refitting
    """
})


TRANSLATIONS["zh"].update({

    "forecasting_title": "电价预测",

    "forecasting_caption": (
        "荷兰 | 日前电力市场 | 2025年独立测试"
    ),

    "forecasting_description": (
        "基于独立测试数据集，对比基准预测方法、机器学习模型"
        "和统计预测模型的表现。通过交互式图表查看历史电价"
        "预测结果，并评估不同时间区间内的模型预测性能。"
    ),

    "forecasting_performance": "电价预测性能",
    "best_model_by_mae": "最优模型（基于MAE）",
    "best_mae": "最低平均绝对误差",
    "mae_improvement": "MAE降幅",
    "evaluation_samples": "评估样本数量",

    "common_evaluation_caption": (
        "所有模型均基于相同的有效时间点进行性能评估，"
        "以保证模型比较的一致性。"
    ),

    "model_comparison": "模型性能对比",
    "evaluation_metric": "评估指标",
    "best_model": "最优模型",
    "other_models": "其他模型",
    "model": "模型",

    "mae_label": "MAE（欧元/MWh）",
    "rmse_label": "RMSE（欧元/MWh）",
    "r2_label": "决定系数 R²",

    "detailed_performance_metrics": "详细性能指标",
    "mae_improvement_percent": "MAE降幅（%）",
    "training_time": "训练时间（秒）",
    "prediction_time": "预测时间（秒）",

    "interactive_forecasting": "交互式电价预测分析",

    "interactive_forecasting_description": (
        "选择电价预测模型和历史日期范围，"
        "对比模型预测电价与实际市场电价。"
    ),

    "delivery_date_range": "电力交付日期范围",
    "delivery_time": "电力交付时间",
    "electricity_price": "电价（欧元/MWh）",
    "actual_price": "实际电价",
    "selected_period_performance": "所选时间区间的预测性能",

    "select_models_and_dates": (
        "请至少选择一种预测方法，并选择完整的日期范围。"
    ),

    "monthly_forecasting_performance": "月度预测性能分析",

    "select_monthly_models": "选择参与月度对比的模型",

    "month": "月份",

    "select_at_least_one_model": "请至少选择一种预测方法。",

    "forecasting_methodology": "电价预测方法",
    "data_feature_engineering": "数据与特征工程",

    "forecasting_data_details": """
- 数据来源：ENTSO-E 欧洲电力透明度平台
- 电力市场：荷兰
- 小时级日前电价数据
- 电力负荷、风电及光伏发电预测数据
- 时间特征与周期性特征
- 历史电价滞后特征
- 滚动统计特征
    """,

    "model_training_optimization": "模型训练与超参数优化",

    "forecasting_training_details": """
- 初始训练集：2022–2023年
- 初始验证集：2024年
- 四折扩展窗口时间序列交叉验证
- 使用 Optuna 对随机森林、XGBoost 和 LightGBM 进行超参数优化
- SARIMA 和 SARIMAX 模型的候选阶数选择
- 最终模型训练集：2022–2024年
- 独立测试集：2025年
    """,

    "evaluation_methodology": "模型评估方法",

    "forecasting_evaluation_details": """
- 平均绝对误差（MAE）
- 均方根误差（RMSE）
- 决定系数（R²）
- 相对于日基准预测的MAE降幅
- 基于相同有效时间点进行评估
- SARIMA 和 SARIMAX 采用逐日滚动预测，不重新拟合模型参数
    """
})

# Battery optimization translations
TRANSLATIONS["en"].update({

    "optimization_title": "Battery Dispatch Optimization",
    "optimization_caption": "Predict-then-Optimize | MILP | HiGHS",

    "optimization_description": """
Configure battery parameters and determine optimal
charging and discharging schedules based on historical
day-ahead electricity price forecasts.

The optimization model maximizes predicted net trading
profit while satisfying battery operating constraints.
    """,

    # Trading configuration
    "trading_configuration": "Trading Configuration",
    "forecasting_model": "Forecasting Model",
    "delivery_date": "Delivery Date",

    # Battery configuration
    "battery_configuration": "Battery Configuration",
    "energy_capacity": "Energy Capacity (MWh)",
    "max_charging_power": "Maximum Charging Power (MW)",
    "max_discharging_power": "Maximum Discharging Power (MW)",
    "charging_efficiency": "Charging Efficiency (%)",
    "discharging_efficiency": "Discharging Efficiency (%)",
    "initial_soc": "Initial State of Charge (%)",
    "final_soc": "Terminal State of Charge (%)",
    "degradation_cost_unit": "Degradation Cost (EUR/MWh)",
    "run_optimization": "Run Optimization",

    # Optimization status
    "no_price_data": "No electricity price data available.",
    "solving_optimization": "Solving battery optimization model...",
    "optimization_failed": "Optimization failed",
    "economic_consistency_error": (
        "Realized profit exceeds the perfect foresight benchmark."
    ),
    "optimization_success": "Optimization completed successfully.",

    # Optimization results
    "optimization_results": "Optimization Results",
    "number_of_periods": "Number of Periods",
    "predicted_profit": "Predicted Profit",
    "realized_profit": "Realized Profit",
    "perfect_foresight": "Perfect Foresight",
    "opportunity_loss": "Opportunity Loss",
    "charged_energy": "Charged Energy",
    "discharged_energy": "Discharged Energy",
    "solving_time": "Solving Time",
    "not_available": "N/A",

    "realized_profit_caption": (
        "Realized profit is calculated using historical actual "
        "prices and the forecast-based dispatch decisions. "
        "It represents simulated rather than actual trading profit."
    ),

    # Dispatch visualization
    "optimal_battery_dispatch": "Optimal Battery Dispatch",
    "electricity_prices": "Electricity Prices",
    "optimal_charging_discharging": "Optimal Charging and Discharging",
    "battery_stored_energy": "Battery Stored Energy",

    "actual_price_trace": "Actual Price",
    "predicted_price": "Predicted Price",
    "charging": "Charging",
    "discharging": "Discharging",
    "stored_energy": "Stored Energy",

    "price_axis": "Price (EUR/MWh)",
    "power_axis": "Power (MW)",
    "energy_axis": "Energy (MWh)",

    # Profit comparison
    "trading_profit_comparison": "Trading Profit Comparison",
    "net_profit_eur": "Net Profit (EUR)",

    # Detailed dispatch results
    "hourly_dispatch_results": "Hourly Dispatch Results",
    "predicted_price_unit": "Predicted Price (EUR/MWh)",
    "actual_price_unit": "Actual Price (EUR/MWh)",
    "charging_power_unit": "Charging Power (MW)",
    "discharging_power_unit": "Discharging Power (MW)",
    "stored_energy_unit": "Stored Energy (MWh)",
    "degradation_cost_eur": "Degradation Cost (EUR)",
    "predicted_profit_eur": "Predicted Profit (EUR)",
    "realized_profit_eur": "Realized Profit (EUR)",
    "download_optimization_results": "Download Optimization Results",

    # Optimization statistics
    "optimization_statistics": "Optimization Model Statistics",
    "decision_variables": "Decision Variables",
    "constraints": "Constraints",
    "final_energy": "Final Energy",

    "optimization_initial_message": (
        "Configure the battery parameters and click "
        "Run Optimization to generate an optimal dispatch schedule."
    ),

    # Mathematical formulation
    "optimization_methodology": "Optimization Methodology",
    "mathematical_formulation": "Mathematical Formulation",

    "milp_description": (
        "The battery dispatch problem is formulated as a "
        "mixed-integer linear programming (MILP) model."
    ),

    "objective_function": "Objective Function",
    "energy_balance": "Energy Balance",
    "operational_constraints": "Operational Constraints",

    "solver_description": """
**Solver:** HiGHS

**Optimization approach:** Deterministic
forecast-based optimization.
    """
})


TRANSLATIONS["zh"].update({

    "optimization_title": "电池储能调度优化",
    "optimization_caption": "先预测、后优化 | MILP | HiGHS",

    "optimization_description": """
通过配置电池储能系统参数，基于历史日前电价预测结果，
计算最优充放电调度方案。

优化模型在满足电池运行约束的条件下，
最大化预测净交易收益。
    """,

    # Trading configuration
    "trading_configuration": "交易参数配置",
    "forecasting_model": "电价预测模型",
    "delivery_date": "电力交付日期",

    # Battery configuration
    "battery_configuration": "电池储能参数配置",
    "energy_capacity": "储能容量（MWh）",
    "max_charging_power": "最大充电功率（MW）",
    "max_discharging_power": "最大放电功率（MW）",
    "charging_efficiency": "充电效率（%）",
    "discharging_efficiency": "放电效率（%）",
    "initial_soc": "初始荷电状态 SOC（%）",
    "final_soc": "终止荷电状态 SOC（%）",
    "degradation_cost_unit": "电池损耗成本（欧元/MWh）",
    "run_optimization": "运行优化",

    # Optimization status
    "no_price_data": "所选日期没有可用的电价数据。",
    "solving_optimization": "正在求解电池储能优化模型……",
    "optimization_failed": "优化求解失败",
    "economic_consistency_error": (
        "实际模拟收益超过完美预知理论收益基准。"
    ),
    "optimization_success": "优化求解成功。",

    # Optimization results
    "optimization_results": "优化结果",
    "number_of_periods": "交易时段数量",
    "predicted_profit": "预测收益",
    "realized_profit": "实际模拟收益",
    "perfect_foresight": "理论最优收益",
    "opportunity_loss": "机会损失",
    "charged_energy": "累计充电量",
    "discharged_energy": "累计放电量",
    "solving_time": "求解时间",
    "not_available": "不适用",

    "realized_profit_caption": (
        "实际模拟收益根据历史实际电价与基于预测电价制定的"
        "充放电调度方案计算得出，代表历史模拟收益，"
        "而非真实市场交易收益。"
    ),

    # Dispatch visualization
    "optimal_battery_dispatch": "最优充放电调度方案",
    "electricity_prices": "电价对比",
    "optimal_charging_discharging": "最优充放电功率",
    "battery_stored_energy": "电池储能状态",

    "actual_price_trace": "实际电价",
    "predicted_price": "预测电价",
    "charging": "充电",
    "discharging": "放电",
    "stored_energy": "电池储能量",

    "price_axis": "电价（欧元/MWh）",
    "power_axis": "功率（MW）",
    "energy_axis": "储能量（MWh）",

    # Profit comparison
    "trading_profit_comparison": "交易收益对比",
    "net_profit_eur": "净收益（欧元）",

    # Detailed dispatch results
    "hourly_dispatch_results": "逐时充放电调度结果",
    "predicted_price_unit": "预测电价（欧元/MWh）",
    "actual_price_unit": "实际电价（欧元/MWh）",
    "charging_power_unit": "充电功率（MW）",
    "discharging_power_unit": "放电功率（MW）",
    "stored_energy_unit": "储能量（MWh）",
    "degradation_cost_eur": "电池损耗成本（欧元）",
    "predicted_profit_eur": "预测收益（欧元）",
    "realized_profit_eur": "实际模拟收益（欧元）",
    "download_optimization_results": "下载优化结果",

    # Optimization statistics
    "optimization_statistics": "优化模型统计信息",
    "decision_variables": "决策变量数量",
    "constraints": "约束条件数量",
    "final_energy": "终止储能量",

    "optimization_initial_message": (
        "请配置电池储能参数，并点击“运行优化”，"
        "生成最优充放电调度方案。"
    ),

    # Mathematical formulation
    "optimization_methodology": "数学优化方法",
    "mathematical_formulation": "数学模型",

    "milp_description": (
        "电池储能调度问题被建模为一个"
        "混合整数线性规划（MILP）问题。"
    ),

    "objective_function": "目标函数",
    "energy_balance": "能量平衡方程",
    "operational_constraints": "运行约束条件",

    "solver_description": """
**优化求解器：** HiGHS

**优化方法：** 基于电价预测的确定性优化。
    """
})




# Trading backtesting translations
TRANSLATIONS["en"].update({'bt_trading_backtesting': 'Trading Backtesting',
 'bt_netherlands_day_ahead_market_january_december_2025': 'Netherlands | Day-ahead Market | '
                                                          'January–December 2025',
 'bt_backtesting_configuration': 'Backtesting Configuration',
 'bt_trading_days': 'Trading Days',
 'bt_battery_capacity': 'Battery Capacity',
 'bt_maximum_power': 'Maximum Power',
 'bt_optimization_runs': 'Optimization Runs',
 'bt_battery_parameters_and_assumptions': 'Battery Parameters and Assumptions',
 'bt_parameter': 'Parameter',
 'bt_value': 'Value',
 'bt_energy_capacity': 'Energy Capacity',
 'bt_minimum_energy': 'Minimum Energy',
 'bt_maximum_charging_power': 'Maximum Charging Power',
 'bt_maximum_discharging_power': 'Maximum Discharging Power',
 'bt_charging_efficiency': 'Charging Efficiency',
 'bt_discharging_efficiency': 'Discharging Efficiency',
 'bt_initial_energy': 'Initial Energy',
 'bt_terminal_energy': 'Terminal Energy',
 'bt_degradation_cost': 'Degradation Cost',
 'bt_time_resolution': 'Time Resolution',
 'bt_1_hour': '1 hour',
 'bt_5_eur_mwh': '5 EUR/MWh',
 'bt_annual_trading_summary': 'Annual Trading Summary',
 'bt_select_forecasting_method': 'Select Forecasting Method',
 'bt_annual_net_profit': 'Annual Net Profit',
 'bt_average_daily_profit': 'Average Daily Profit',
 'bt_profit_capture_ratio': 'Profit Capture Ratio',
 'bt_profitable_days': 'Profitable Days',
 'bt_perfect_foresight_is_a_theoretical_benchmark_rather_than_a_deployable_forecasting_strategy': 'Perfect '
                                                                                                  'Foresight '
                                                                                                  'is '
                                                                                                  'a '
                                                                                                  'theoretical '
                                                                                                  'benchmark '
                                                                                                  'rather '
                                                                                                  'than '
                                                                                                  'a '
                                                                                                  'deployable '
                                                                                                  'forecasting '
                                                                                                  'strategy.',
 'bt_trading_performance_comparison': 'Trading Performance Comparison',
 'bt_select_models_for_comparison': 'Select Models for Comparison',
 'bt_please_select_at_least_one_model': 'Please select at least one model.',
 'bt_cumulative_trading_profit': '#### Cumulative Trading Profit',
 'bt_delivery_date': 'Delivery Date',
 'bt_cumulative_net_profit_eur': 'Cumulative Net Profit (EUR)',
 'bt_forecasting_method': 'Forecasting Method',
 'bt_cumulative_profit_is_calculated_by_summing_daily_realized_net_trading_profits': 'Cumulative '
                                                                                     'profit is '
                                                                                     'calculated '
                                                                                     'by summing '
                                                                                     'daily '
                                                                                     'realized net '
                                                                                     'trading '
                                                                                     'profits.',
 'bt_annual_trading_profit': '#### Annual Trading Profit',
 'bt_annual_net_profit_million_eur': 'Annual Net Profit (Million EUR)',
 'bt_monthly_trading_performance': 'Monthly Trading Performance',
 'bt_delivery_month': 'Delivery Month',
 'bt_monthly_net_profit_eur': 'Monthly Net Profit (EUR)',
 'bt_monthly_trading_profit_table': 'Monthly Trading Profit Table',
 'bt_daily_trading_performance': 'Daily Trading Performance',
 'bt_select_model_for_daily_analysis': 'Select Model for Daily Analysis',
 'bt_trading_date_range': 'Trading Date Range',
 'bt_no_trading_results_available_for_this_period': 'No trading results available for this period.',
 'bt_period_net_profit': 'Period Net Profit',
 'bt_perfect_foresight_profit': 'Perfect Foresight Profit',
 'bt_loss_making_days': 'Loss-making Days',
 'bt_predicted_profit': 'Predicted Profit',
 'bt_realized_profit': 'Realized Profit',
 'bt_daily_net_profit_eur': 'Daily Net Profit (EUR)',
 'bt_daily_realized_profit': '#### Daily Realized Profit',
 'bt_profitable': 'Profitable',
 'bt_loss_making': 'Loss-making',
 'bt_break_even': 'Break-even',
 'bt_realized_net_profit_eur': 'Realized Net Profit (EUR)',
 'bt_trading_result': 'Trading Result',
 'bt_detailed_backtesting_results': 'Detailed Backtesting Results',
 'bt_download_selected_backtesting_results': 'Download Selected Backtesting Results',
 'bt_please_select_a_complete_date_range': 'Please select a complete date range.',
 'bt_backtesting_methodology': 'Backtesting Methodology',
 'bt_daily_trading_simulation': 'Daily Trading Simulation',
 'bt_economic_evaluation': 'Economic Evaluation',
 'bt_realized_net_profit': '**Realized Net Profit**',
 'bt_opportunity_loss': 'Opportunity Loss',
 'bt_annual_profit_capture_ratio': '**Annual Profit Capture Ratio**',
 'bt_backtesting_assumptions_and_limitations': 'Backtesting Assumptions and Limitations',
 'bt_model': 'Model',
 'bt_month': 'Month',
 'bt_charged_energy_mwh': 'Charged Energy (MWh)',
 'bt_discharged_energy_mwh': 'Discharged Energy (MWh)',
 'bt_degradation_cost_eur': 'Degradation Cost (EUR)',
 'bt_solving_time_s': 'Solving Time (s)',
 'bt_76': 'Explore historical battery arbitrage performance\n'
          'across different electricity price forecasting methods.\n'
          '\n'
          'Daily dispatch decisions are optimized using predicted\n'
          'electricity prices and evaluated using actual market\n'
          'prices.',
 'bt_77': 'Each delivery day is optimized independently,\n'
          'with identical initial and terminal energy levels.\n'
          '\n'
          'All forecasting methods use the same battery\n'
          'configuration and optimization constraints.',
 'bt_78': '1. Extract predicted electricity prices for each\n'
          '   delivery day.\n'
          '\n'
          '2. Optimize battery charging and discharging\n'
          '   schedules using the predicted prices.\n'
          '\n'
          '3. Keep the optimized dispatch decisions fixed.\n'
          '\n'
          '4. Calculate realized trading profits using\n'
          '   actual electricity prices.\n'
          '\n'
          '5. Optimize the same battery model using actual\n'
          '   prices to obtain the Perfect Foresight benchmark.\n'
          '\n'
          '6. Repeat the procedure for all delivery days\n'
          '   and forecasting methods.',
 'bt_79': '- Historical simulation rather than live trading.\n'
          '- Fixed battery technical and economic parameters.\n'
          '- Independent daily optimization.\n'
          '- Identical initial and terminal energy levels.\n'
          '- Full execution at historical market prices.\n'
          '- No market impact or liquidity constraints.\n'
          '- No capital investment or financing costs.\n'
          '- No additional grid fees or market participation costs.\n'
          '- Hourly representation of electricity prices,\n'
          '  including aggregated 15-minute prices in late 2025.\n'
          '- Perfect Foresight is a theoretical upper bound\n'
          '  under the same operating constraints.',
 'bt_profitable_days_ratio': 'Profitable Days Ratio'})

TRANSLATIONS["zh"].update({'bt_trading_backtesting': '交易回测',
 'bt_netherlands_day_ahead_market_january_december_2025': '荷兰 | 日前电力市场 | 2025年1月至12月',
 'bt_backtesting_configuration': '回测参数配置',
 'bt_trading_days': '交易天数',
 'bt_battery_capacity': '储能容量',
 'bt_maximum_power': '最大功率',
 'bt_optimization_runs': '优化求解次数',
 'bt_battery_parameters_and_assumptions': '电池参数与假设',
 'bt_parameter': '参数',
 'bt_value': '数值',
 'bt_energy_capacity': '储能容量',
 'bt_minimum_energy': '最低储能量',
 'bt_maximum_charging_power': '最大充电功率',
 'bt_maximum_discharging_power': '最大放电功率',
 'bt_charging_efficiency': '充电效率',
 'bt_discharging_efficiency': '放电效率',
 'bt_initial_energy': '初始储能量',
 'bt_terminal_energy': '终止储能量',
 'bt_degradation_cost': '电池损耗成本',
 'bt_time_resolution': '时间分辨率',
 'bt_1_hour': '1小时',
 'bt_5_eur_mwh': '5 欧元/MWh',
 'bt_annual_trading_summary': '年度交易概览',
 'bt_select_forecasting_method': '选择预测方法',
 'bt_annual_net_profit': '年度净收益',
 'bt_average_daily_profit': '日均收益',
 'bt_profit_capture_ratio': '收益捕获率',
 'bt_profitable_days': '盈利天数',
 'bt_perfect_foresight_is_a_theoretical_benchmark_rather_than_a_deployable_forecasting_strategy': '完美预知是理论基准，而非可实际部署的预测策略。',
 'bt_trading_performance_comparison': '交易收益对比',
 'bt_select_models_for_comparison': '选择参与对比的模型',
 'bt_please_select_at_least_one_model': '请至少选择一个模型。',
 'bt_cumulative_trading_profit': '#### 累计交易收益',
 'bt_delivery_date': '电力交付日期',
 'bt_cumulative_net_profit_eur': '累计净收益（欧元）',
 'bt_forecasting_method': '预测方法',
 'bt_cumulative_profit_is_calculated_by_summing_daily_realized_net_trading_profits': '累计收益为每日实际模拟净收益之和。',
 'bt_annual_trading_profit': '#### 年度交易收益',
 'bt_annual_net_profit_million_eur': '年度净收益（百万欧元）',
 'bt_monthly_trading_performance': '月度交易收益表现',
 'bt_delivery_month': '电力交付月份',
 'bt_monthly_net_profit_eur': '月度净收益（欧元）',
 'bt_monthly_trading_profit_table': '月度交易收益表',
 'bt_daily_trading_performance': '每日交易收益表现',
 'bt_select_model_for_daily_analysis': '选择每日分析模型',
 'bt_trading_date_range': '交易日期范围',
 'bt_no_trading_results_available_for_this_period': '该时间区间没有可用的交易结果。',
 'bt_period_net_profit': '区间净收益',
 'bt_perfect_foresight_profit': '理论最优收益',
 'bt_loss_making_days': '亏损天数',
 'bt_predicted_profit': '预测收益',
 'bt_realized_profit': '实际模拟收益',
 'bt_daily_net_profit_eur': '每日净收益（欧元）',
 'bt_daily_realized_profit': '#### 每日实际模拟收益',
 'bt_profitable': '盈利',
 'bt_loss_making': '亏损',
 'bt_break_even': '盈亏平衡',
 'bt_realized_net_profit_eur': '实际模拟净收益（欧元）',
 'bt_trading_result': '交易结果',
 'bt_detailed_backtesting_results': '详细回测结果',
 'bt_download_selected_backtesting_results': '下载所选回测结果',
 'bt_please_select_a_complete_date_range': '请选择完整的日期范围。',
 'bt_backtesting_methodology': '回测方法',
 'bt_daily_trading_simulation': '逐日交易模拟',
 'bt_economic_evaluation': '经济收益评估',
 'bt_realized_net_profit': '**实际模拟净收益**',
 'bt_opportunity_loss': '机会损失',
 'bt_annual_profit_capture_ratio': '**年度收益捕获率**',
 'bt_backtesting_assumptions_and_limitations': '回测假设与局限性',
 'bt_model': '模型',
 'bt_month': '月份',
 'bt_charged_energy_mwh': '累计充电量（MWh）',
 'bt_discharged_energy_mwh': '累计放电量（MWh）',
 'bt_degradation_cost_eur': '电池损耗成本（欧元）',
 'bt_solving_time_s': '求解时间（秒）',
 'bt_76': '探索不同电价预测方法下的历史电池套利表现。\n\n每日充放电调度基于预测电价优化，并使用实际市场电价评估。',
 'bt_77': '每个交付日独立优化，初始与终止储能量相同。\n\n所有预测方法采用相同的电池配置与优化约束。',
 'bt_78': '1. 提取每个交付日的预测电价。\n'
          '2. 根据预测电价优化电池充放电调度。\n'
          '3. 固定优化得到的调度决策。\n'
          '4. 使用实际电价计算实际模拟交易收益。\n'
          '5. 使用实际电价优化相同的电池模型，获得完美预知基准。\n'
          '6. 对所有交付日及预测方法重复上述流程。',
 'bt_79': '- 历史模拟而非真实交易。\n'
          '- 固定电池技术与经济参数。\n'
          '- 逐日独立优化。\n'
          '- 初始与终止储能量相同。\n'
          '- 假设按历史市场价格全部成交。\n'
          '- 不考虑市场冲击或流动性约束。\n'
          '- 不包含资本投资与融资成本。\n'
          '- 不包含额外电网费用或市场参与成本。\n'
          '- 采用小时级电价，包括2025年末聚合后的15分钟电价。\n'
          '- 完美预知为相同运行约束下的理论收益上限。',
 'bt_profitable_days_ratio': '盈利天数占比'})


# Performance analysis translations

TRANSLATIONS['en'].update({
    'perf_01': 'Performance & Risk Analysis',
    'perf_02': 'Key Performance Indicators',
    'perf_03': 'Highest Annual Profit',
    'perf_04': 'Highest Profit Capture',
    'perf_05': 'Lowest Maximum Drawdown',
    'perf_06': 'Highest Profitable Days Ratio',
    'perf_07': 'Select Forecasting Methods for Analysis',
    'perf_08': 'Please select at least one forecasting method.',
    'perf_09': 'Profit Capture Ratio',
    'perf_10': 'Profit Capture Ratio (%)',
    'perf_11': 'Forecasting Method',
    'perf_12': 'Opportunity Loss',
    'perf_13': 'Annual Opportunity Loss (EUR)',
    'perf_14': 'Daily Profit Distribution',
    'perf_15': 'Daily Realized Profit (EUR)',
    'perf_16': 'Maximum Drawdown',
    'perf_17': 'Maximum Drawdown (EUR)',
    'perf_18': '#### Drawdown over Time',
    'perf_19': 'Delivery Date',
    'perf_20': 'Drawdown (EUR)',
    'perf_21': 'Trading Profitability',
    'perf_22': 'Profitable',
    'perf_23': 'Loss-making',
    'perf_24': 'Break-even',
    'perf_25': 'Number of Trading Days',
    'perf_26': 'Trading Result',
    'perf_27': 'Risk-Return Trade-off',
    'perf_28': 'Select Risk Metric',
    'perf_29': 'Daily Profit Standard Deviation',
    'perf_30': 'Daily Profit Standard Deviation (EUR)',
    'perf_31': 'Non-dominated',
    'perf_32': 'Dominated',
    'perf_33': 'Annual Net Profit (Million EUR)',
    'perf_34': 'Strategy Status',
    'perf_35': 'Pareto Frontier',
    'perf_36': '**Non-dominated strategies:** ',
    'perf_37': 'Overall Performance Comparison',
    'perf_38': 'Annual Net Profit (EUR)',
    'perf_39': 'Average Daily Profit (EUR)',
    'perf_40': 'Daily Profit Std (EUR)',
    'perf_41': 'Profitable Days (%)',
    'perf_42': 'Profit Capture (%)',
    'perf_43': 'Opportunity Loss (EUR)',
    'perf_44': 'Download Performance Results',
    'perf_45': 'Performance Evaluation Methodology',
    'perf_46': 'Profitable Days Ratio',
    'perf_47': 'Risk-Return Pareto Analysis',
    'perf_48': 'Analysis Limitations',
    'perf_49': 'Economic Evaluation | Risk Analysis | 2025 Backtesting',
    'perf_50': 'Evaluate the economic performance, profitability,\nand risk characteristics of forecast-based battery\ntrading strategies.\n\nCompare trading outcomes beyond forecasting accuracy\nand identify strategies that provide attractive\nrisk-return trade-offs.',
    'perf_51': 'Perfect Foresight is excluded from the strategy rankings because it requires advance knowledge of actual prices.',
    'perf_52': 'The profit capture ratio measures how much of the\ntheoretical maximum trading profit is captured by\neach forecast-based strategy.',
    'perf_53': 'Opportunity loss represents the difference between\nthe Perfect Foresight benchmark and the realized\ntrading profit of a forecast-based strategy.\n\nLower values indicate better economic performance.',
    'perf_54': 'Compare the distribution of daily realized profits,\nincluding median profits, variability, extreme\nobservations, and loss-making days.',
    'perf_55': 'Maximum drawdown measures the largest decline\nfrom a historical peak in cumulative trading profit.\n\nIt provides an indication of downside risk during\nthe backtesting period.',
    'perf_56': 'Drawdown is measured in absolute EUR based on cumulative daily trading profit, not portfolio equity.',
    'perf_57': 'Non-dominated strategies are identified by maximizing annual profit and minimizing the selected risk metric among the currently selected forecasting methods.',
    'perf_58': 'The percentage of theoretical maximum trading\nprofit captured by a forecast-based strategy.',
    'perf_59': 'The difference between theoretical maximum profit\nand realized trading profit.',
    'perf_60': 'The largest peak-to-trough decline in cumulative\ndaily trading profit, measured in absolute EUR.',
    'perf_61': 'A strategy is non-dominated if no other selected\nstrategy provides both higher or equal annual\nprofit and lower or equal risk, with at least\none strict improvement.\n\nThe Pareto frontier highlights strategies offering\ndifferent trade-offs between profitability and risk.',
    'perf_62': '- Results are based on one historical test year.\n- Simulated profits are not actual investment returns.\n- Maximum drawdown uses daily cumulative profits.\n- Capital investment and financing costs are excluded.\n- Additional market participation costs are excluded.\n- Historical performance does not guarantee\n  future profitability.',
    'perf_pf': 'Perfect Foresight',
})

TRANSLATIONS['zh'].update({
    'perf_01': '收益与风险分析',
    'perf_02': '核心绩效指标',
    'perf_03': '最高年度净收益',
    'perf_04': '最高收益捕获率',
    'perf_05': '最低最大回撤',
    'perf_06': '最高盈利天数占比',
    'perf_07': '选择参与分析的预测方法',
    'perf_08': '请至少选择一种预测方法。',
    'perf_09': '收益捕获率',
    'perf_10': '收益捕获率（%）',
    'perf_11': '预测方法',
    'perf_12': '机会损失',
    'perf_13': '年度机会损失（欧元）',
    'perf_14': '每日收益分布',
    'perf_15': '每日实际模拟收益（欧元）',
    'perf_16': '最大回撤',
    'perf_17': '最大回撤（欧元）',
    'perf_18': '#### 回撤时间序列',
    'perf_19': '电力交付日期',
    'perf_20': '回撤（欧元）',
    'perf_21': '交易盈利情况',
    'perf_22': '盈利',
    'perf_23': '亏损',
    'perf_24': '盈亏平衡',
    'perf_25': '交易天数',
    'perf_26': '交易结果',
    'perf_27': '风险与收益权衡',
    'perf_28': '选择风险指标',
    'perf_29': '每日收益标准差',
    'perf_30': '每日收益标准差（欧元）',
    'perf_31': '非支配',
    'perf_32': '被支配',
    'perf_33': '年度净收益（百万欧元）',
    'perf_34': '策略状态',
    'perf_35': 'Pareto 前沿',
    'perf_36': '**非支配策略：** ',
    'perf_37': '综合绩效对比',
    'perf_38': '年度净收益（欧元）',
    'perf_39': '日均收益（欧元）',
    'perf_40': '每日收益标准差（欧元）',
    'perf_41': '盈利天数占比（%）',
    'perf_42': '收益捕获率（%）',
    'perf_43': '机会损失（欧元）',
    'perf_44': '下载绩效分析结果',
    'perf_45': '绩效评估方法',
    'perf_46': '盈利天数占比',
    'perf_47': '风险与收益 Pareto 分析',
    'perf_48': '分析局限性',
    'perf_49': '经济评估 | 风险分析 | 2025年回测',
    'perf_50': '评估基于电价预测的电池交易策略的经济表现、盈利能力与风险特征。\n\n在预测准确性之外比较交易结果，并识别具有良好风险与收益权衡的策略。',
    'perf_51': '完美预知需要提前知道实际电价，因此不参与可部署策略的排名。',
    'perf_52': '收益捕获率衡量各基于预测的策略能够获得理论最大交易收益的比例。',
    'perf_53': '机会损失表示完美预知理论基准与基于预测的策略实际模拟收益之间的差额。\n\n数值越低，经济表现越好。',
    'perf_54': '比较每日实际模拟收益的分布，包括收益中位数、波动性、极端观测值及亏损天数。',
    'perf_55': '最大回撤衡量累计交易收益相对于历史峰值的最大下降幅度，反映回测期间的下行风险。',
    'perf_56': '回撤以每日累计交易收益为基础，使用欧元绝对金额衡量，而非投资组合净值。',
    'perf_57': '在当前选择的预测方法中，通过最大化年度收益并最小化所选风险指标识别非支配策略。',
    'perf_58': '基于预测的策略所获得的理论最大交易收益的百分比。',
    'perf_59': '理论最大收益与实际模拟交易收益之间的差额。',
    'perf_60': '每日累计交易收益从峰值到谷值的最大下降幅度，以欧元绝对金额衡量。',
    'perf_61': '如果不存在另一种所选策略同时具有更高或相等的年度收益、更低或相等的风险，并且至少一个指标严格更优，则该策略为非支配策略。\n\nPareto 前沿展示盈利能力与风险之间的不同权衡。',
    'perf_62': '- 结果仅基于一个历史测试年份。\n- 模拟收益并非实际投资回报。\n- 最大回撤基于每日累计收益计算。\n- 不包含资本投资及融资成本。\n- 不包含额外市场参与成本。\n- 历史表现不能保证未来盈利。',
    'perf_pf': '完美预知',
})
