"""
Dashboard Styling

This module defines the global visual styling for the
electricity trading and battery optimization dashboard.
"""

import streamlit as st


def apply_custom_styles():

    st.markdown(
        """
        <style>

        /* Main page layout */
        .block-container {
            max-width: 1500px;
            padding-top: 2rem;
            padding-bottom: 3rem;
            padding-left: 2rem;
            padding-right: 2rem;
        }

        /* Page headings */
        h1 {
            color: #14253D;
            font-weight: 750;
            letter-spacing: -0.8px;
        }

        h2 {
            color: #1E293B;
            font-weight: 650;
        }

        h3 {
            color: #334155;
            font-weight: 600;
        }

        /* Metric cards */
        [data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 16px;
            height: 130px !important;
            min-height: 130px !important;
            max-height: 130px !important;
            box-sizing: border-box;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
        }

        [data-testid="stMetricLabel"] {
            color: #64748B;
            font-size: 0.85rem;
            font-weight: 500;
        }

        [data-testid="stMetricValue"] {
            color: #14253D;
            font-size: clamp(1.1rem, 2vw, 1.8rem);
            font-weight: 700;
        }

        /* Plotly charts */
        [data-testid="stPlotlyChart"] {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 12px;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
        }

        /* Data tables */
        [data-testid="stDataFrame"] {
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            overflow: hidden;
        }

        /* Forms */
        [data-testid="stForm"] {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 24px;
        }

        /* Expandable sections */
        [data-testid="stExpander"] {
            background-color: #FFFFFF;
            border-radius: 8px;
        }

        /* Buttons */
        .stButton > button,
        .stDownloadButton > button,
        .stFormSubmitButton > button {
            border-radius: 8px;
            font-weight: 600;
            min-height: 42px;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            border-right: 1px solid #203650;
        }

        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            color: #FFFFFF;
        }

        [data-testid="stSidebar"] a {
            color: #93C5FD;
            text-decoration: none;
        }

        /* Sidebar navigation */
        [data-testid="stSidebarNav"] a {
            border-radius: 8px;
            margin-bottom: 4px;
        }

        [data-testid="stSidebarNav"] a:hover {
            background-color: #203650;
        }

        [data-testid="stSidebarNav"] a[aria-current="page"] {
            background-color: #2563EB;
            color: #FFFFFF;
        }

        /* Section dividers */
        hr {
            border-color: #E2E8F0;
            margin-top: 1.5rem;
            margin-bottom: 1.5rem;
        }

        /* Captions */
        [data-testid="stCaptionContainer"] {
            color: #64748B;
        }

        [data-testid="stSidebar"]
        [data-testid="stCaptionContainer"] {
            color: #94A3B8;
        }

        /* Mobile layout */
        @media (max-width: 768px) {

            .block-container {
                padding-left: 1rem;
                padding-right: 1rem;
            }

            [data-testid="stMetric"] {
                padding: 12px;
            }

        }

        </style>
        """,
        unsafe_allow_html=True
    )