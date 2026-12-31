"""
Electricity Trading and Battery Optimization Dashboard

Main application entry point responsible for global
configuration, styling, language selection, and
multipage navigation.
"""

from pathlib import Path

import streamlit as st

from dashboard.styles import apply_custom_styles
from dashboard.translations import t, get_language


# Asset paths
ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"

PROFILE_PATH = ASSETS / "profile.jpg"
CV_EN_PATH = ASSETS / "Jialiang_Guo_CV.pdf"
CV_ZH_PATH = ASSETS / "Jialiang_Guo_CV_CN.pdf"


# Initialize language
if "language" not in st.session_state:
    st.session_state.language = "en"


# Global page configuration
st.set_page_config(
    page_title=t("app_title"),
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Apply global styling
apply_custom_styles()


# Language selection
with st.sidebar:

    st.radio(
        "Language / 语言",
        options=["en", "zh"],
        format_func=lambda x: {
            "en": "English",
            "zh": "中文"
        }[x],
        key="language",
        horizontal=True
    )


# Dashboard pages
pages = [
    st.Page(
        "dashboard/overview.py",
        title=t("overview"),
        icon=":material/home:",
        default=True
    ),

    st.Page(
        "dashboard/forecasting.py",
        title=t("forecasting"),
        icon=":material/show_chart:",
        url_path="forecasting"
    ),

    st.Page(
        "dashboard/optimization.py",
        title=t("optimization"),
        icon=":material/battery_charging_full:",
        url_path="optimization"
    ),

    st.Page(
        "dashboard/backtesting.py",
        title=t("backtesting"),
        icon=":material/account_balance_wallet:",
        url_path="backtesting"
    ),

    st.Page(
        "dashboard/performance.py",
        title=t("performance"),
        icon=":material/analytics:",
        url_path="performance"
    )
]


# Sidebar information
with st.sidebar:

    st.title(t("sidebar_title"))

    st.caption(t("framework"))

    st.divider()

    st.markdown(f"#### {t('project_information')}")

    st.markdown(
        f"""
        **{t('market')}:** {t('netherlands')}

        **{t('dataset')}:** 2022–2025

        **{t('test_period')}:** 2025

        **{t('optimization_method')}:** MILP
        """
    )

    st.divider()

    # Developer information
    st.markdown(f"#### {t('about_developer')}")

    if PROFILE_PATH.exists():

        left, center, right = st.columns([1, 2, 1])

        with center:
            st.image(
                str(PROFILE_PATH),
                width="stretch"
            )

    st.markdown(
        f"""
        <div style="text-align: center;">
            <h3 style="margin-bottom: 4px;">
                {t('developer_name')}
            </h3>
            <p style="color: #CBD5E1; font-size: 14px;">
                {t('developer_title')}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.link_button(
        t("github"),
        "https://github.com/AshbornGuo/electricity_price_forecasting_battery_optimization",
        icon=":material/code:",
        width="stretch"
    )

    st.link_button(
        t("linkedin"),
        "https://www.linkedin.com/in/jialiang-guo-a30a20322/",
        icon=":material/person:",
        width="stretch"
    )

    # Select CV according to language
    if get_language() == "zh" and CV_ZH_PATH.exists():
        cv_path = CV_ZH_PATH
    else:
        cv_path = CV_EN_PATH

    if cv_path.exists():

        st.download_button(
            label=t("download_cv"),
            data=cv_path.read_bytes(),
            file_name=cv_path.name,
            mime="application/pdf",
            icon=":material/download:",
            width="stretch"
        )

    st.divider()

    st.caption(f"{t('version')} 1.3")


# Application navigation
navigation = st.navigation(pages)

navigation.run()