"""
Electricity Trading and Battery Optimization Dashboard

Main application entry point responsible for global
configuration, styling, and multipage navigation.
"""

from pathlib import Path

import streamlit as st

from dashboard.styles import apply_custom_styles


# Asset paths
ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"

PROFILE_PATH = ASSETS / "profile.jpg"
CV_PATH = ASSETS / "Jialiang_Guo_CV.pdf"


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

    # Developer information
    st.markdown("#### About the Developer")

    if PROFILE_PATH.exists():

        left, center, right = st.columns([1, 2, 1])

        with center:
            st.image(
                str(PROFILE_PATH),
                width="stretch"
            )

    st.markdown(
        """
        <div style="text-align: center;">
            <h3 style="margin-bottom: 4px;">
                Jialiang Guo
            </h3>
            <p style="color: #CBD5E1; font-size: 14px;">
                AI & Optimisation Engineer
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.link_button(
        "GitHub Repository",
        "https://github.com/AshbornGuo/electricity_price_forecasting_battery_optimization",
        icon=":material/code:",
        width="stretch"
    )

    st.link_button(
        "LinkedIn Profile",
        "https://www.linkedin.com/in/jialiang-guo-a30a20322/",
        icon=":material/person:",
        width="stretch"
    )

    if CV_PATH.exists():

        st.download_button(
            label="Download CV (PDF)",
            data=CV_PATH.read_bytes(),
            file_name="Jialiang_Guo_CV.pdf",
            mime="application/pdf",
            icon=":material/download:",
            width="stretch"
        )

    st.divider()

    st.caption("Version 1.1")


# Application navigation
navigation = st.navigation(pages)

navigation.run()