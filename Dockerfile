# Base Python environment
FROM python:3.13-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set working directory
WORKDIR /app

# Install dashboard dependencies
COPY requirements-dashboard.txt .

RUN pip install --no-cache-dir -r requirements-dashboard.txt

# Copy dashboard application
COPY app.py .
COPY dashboard/ dashboard/
COPY .streamlit/ .streamlit/

# Copy battery optimization module
COPY scr/optimizer/battery_optimization_highs.py scr/optimizer/

# Copy forecasting results
COPY results/final_testing/test_results.csv results/final_testing/
COPY results/final_testing/test_predictions.csv results/final_testing/
COPY results/final_testing/monthly_mae.csv results/final_testing/

# Copy battery backtesting results
COPY results/battery_backtesting/annual/daily_profit.csv results/battery_backtesting/annual/

# Copy performance analysis results
COPY results/battery_backtesting/analysis/annual_performance.csv results/battery_backtesting/analysis/

COPY assets/ assets/

# Expose Streamlit port
EXPOSE 8501

# Start Streamlit application
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]