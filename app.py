"""
Electricity Trading and Battery Optimization Dashboard

Main application entry point responsible for global
configuration, styling, and multipage navigation.
"""

import streamlit as st

from dashboard.styles import apply_custom_styles


# Global page configuration
st.set_page_config(
    page_title="Electricity Trading & Battery Optimization",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Apply global styling
apply_custom_styles()


# Dashboard pages
pages = [
    st.Page(
        "dashboard/overview.py",
        title="Project Overview",
        icon=":material/home:",
        default=True
    ),

    st.Page(
        "dashboard/forecasting.py",
        title="Price Forecasting",
        icon=":material/show_chart:"
    ),

    st.Page(
        "dashboard/optimization.py",
        title="Battery Optimization",
        icon=":material/battery_charging_full:"
    ),

    st.Page(
        "dashboard/backtesting.py",
        title="Trading Backtesting",
        icon=":material/account_balance_wallet:"
    ),

    st.Page(
        "dashboard/performance.py",
        title="Performance Analysis",
        icon=":material/analytics:"
    )
]


# Sidebar information
with st.sidebar:

    st.title("⚡ Energy Trading")

    st.caption(
        "Predict-then-Optimize Framework"
    )

    st.divider()

    st.markdown("#### Project Information")

    st.markdown(
        """
        **Market:** Netherlands

        **Dataset:** 2022–2025

        **Test Period:** 2025

        **Optimization:** MILP
        """
    )

    st.divider()

    st.markdown(
        """
        [GitHub Repository](
        https://github.com/AshbornGuo/electricity_price_forecasting_battery_optimization
        )
        """
    )

    st.caption("Developed by Jialiang Guo")

    st.caption("Version 1.0")


# Application navigation
navigation = st.navigation(pages)

navigation.run()