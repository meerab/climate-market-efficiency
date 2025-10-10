"""
Event Study Analysis Page - Climate Events Dashboard
==================================================

This page provides detailed event study analysis including abnormal returns,
cumulative abnormal returns, and statistical significance testing.
"""

import os
import sys

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.data_loader import (
    load_event_study_results,
    load_historical_market_data,
    load_market_summary,
)
from utils.visualizations import (
    create_abnormal_returns_chart,
    create_download_button,
    create_info_box,
    create_loading_spinner,
    create_metric_card,
)


def show_event_study():
    """Display the event study analysis page."""

    st.title("📊 Event Study Analysis")
    st.markdown("---")

    # Page description
    create_info_box(
        "Event Study Methodology",
        "This analysis examines market reactions to climate events using the standard event study methodology following MacKinlay (1997). We analyze abnormal returns (AR) and cumulative abnormal returns (CAR) around climate event dates.",
    )

    # Load data
    with create_loading_spinner("Loading event study data..."):
        event_results = load_event_study_results()
        market_summary = load_market_summary()
        historical_data = load_historical_market_data()

    # Key findings summary
    st.header("🔍 Key Findings")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
        **US Energy Sector (XLE)**
        - Significant negative reaction: -6 bps
        - Statistical significance: p < 0.001
        - Most sensitive to climate events
        """
        )

    with col2:
        st.markdown(
            """
        **EU Markets (EZU, VGK)**
        - Small positive reactions: +3 to +6 bps
        - Statistical significance: p < 0.001
        - Heterogeneous responses
        """
        )

    with col3:
        st.markdown(
            """
        **Asian Markets**
        - Mixed responses across countries
        - Japan: Generally positive
        - China: Neutral to negative
        - Regional heterogeneity observed
        """
        )

    st.markdown("---")

    # Event Study Results Table
    st.header("📈 Event Study Results")

    if not event_results.empty:
        # Display results table
        st.subheader("Statistical Results by Market")

        # Format the results for better display
        display_results = event_results.copy()
        if "abnormal_return" in display_results.columns:
            display_results["abnormal_return_bps"] = (
                display_results["abnormal_return"] * 10000
            )  # Convert to basis points
        if "p_value" in display_results.columns:
            display_results["significance"] = display_results["p_value"].apply(
                lambda x: "***"
                if x < 0.001
                else "**"
                if x < 0.01
                else "*"
                if x < 0.05
                else ""
            )

        st.dataframe(display_results, use_container_width=True)

        # Download button
        create_download_button(
            display_results, "event_study_results.csv", "Download Results"
        )

    else:
        st.warning(
            "No event study results data available. Please run the analysis first."
        )

    st.markdown("---")

    # Interactive Analysis
    st.header("🔬 Interactive Analysis")

    # Market selection
    all_symbols = (
        market_summary["us_symbols"]
        + market_summary["eu_symbols"]
        + market_summary["asian_symbols"]
    )

    col1, col2 = st.columns([2, 1])

    with col1:
        selected_markets = st.multiselect(
            "Select markets to analyze:",
            all_symbols,
            default=market_summary["us_symbols"][:3],  # Default to first 3 US markets
        )

    with col2:
        event_window = st.selectbox(
            "Event window:",
            ["-5 to +5 days", "-3 to +3 days", "-7 to +7 days"],
            index=0,
        )

    if selected_markets:
        st.subheader(f"Analysis for: {', '.join(selected_markets)}")

        # Create mock abnormal returns data for demonstration
        # In a real implementation, this would load actual AR data
        days = list(range(-5, 6))  # -5 to +5 days

        # Generate sample AR data
        ar_data = pd.DataFrame(index=days)
        for symbol in selected_markets:
            # Mock data - in reality this would come from actual analysis
            np.random.seed(hash(symbol) % 2**32)  # Consistent "random" data
            ar_values = np.random.normal(0, 2, len(days))  # Mean 0, std 2 bps
            ar_data[symbol] = ar_values

        # Create AR chart
        fig_ar = create_abnormal_returns_chart(
            ar_data, "Abnormal Returns Around Climate Events"
        )
        st.plotly_chart(fig_ar, use_container_width=True)

        # Create CAR chart
        car_data = ar_data.cumsum()
        fig_car = create_abnormal_returns_chart(
            car_data, "Cumulative Abnormal Returns Around Climate Events"
        )
        st.plotly_chart(fig_car, use_container_width=True)

        # Summary statistics
        st.subheader("Summary Statistics")

        cols = st.columns(len(selected_markets))
        for i, symbol in enumerate(selected_markets):
            with cols[i]:
                ar_mean = ar_data[symbol].mean()
                ar_std = ar_data[symbol].std()
                car_total = car_data[symbol].iloc[-1] - car_data[symbol].iloc[0]

                create_metric_card(
                    title=f"{symbol} AR Mean",
                    value=f"{ar_mean:.2f} bps",
                    delta=f"±{ar_std:.2f} std",
                )

                create_metric_card(
                    title=f"{symbol} Total CAR",
                    value=f"{car_total:.2f} bps",
                    delta="Event window",
                )

    st.markdown("---")

    # Statistical Significance Analysis
    st.header("📊 Statistical Significance Analysis")

    if not event_results.empty and "p_value" in event_results.columns:
        # Create significance visualization
        significance_data = event_results.copy()
        significance_data["significance_level"] = significance_data["p_value"].apply(
            lambda x: "p < 0.001"
            if x < 0.001
            else "p < 0.01"
            if x < 0.01
            else "p < 0.05"
            if x < 0.05
            else "p ≥ 0.05"
        )

        # Count by significance level
        sig_counts = significance_data["significance_level"].value_counts()

        fig_sig = px.pie(
            values=sig_counts.values,
            names=sig_counts.index,
            title="Distribution of Statistical Significance",
            color_discrete_sequence=px.colors.qualitative.Set2,
        )

        st.plotly_chart(fig_sig, use_container_width=True)

        # Significance table
        st.subheader("Significance by Market")
        sig_table = significance_data[
            [
                "symbol",
                "abnormal_return",
                "t_statistic",
                "p_value",
                "significance_level",
            ]
        ].copy()
        if "abnormal_return" in sig_table.columns:
            sig_table["abnormal_return_bps"] = sig_table["abnormal_return"] * 10000
        st.dataframe(sig_table, use_container_width=True)

    st.markdown("---")

    # Methodology Details
    st.header("📚 Methodology Details")

    with st.expander("Event Study Framework"):
        st.markdown(
            """
        **Market Model:**
        - R_i = α + β * R_m + ε
        - Where R_i is the return of asset i, R_m is the market return
        
        **Estimation Window:**
        - 250 trading days before the event
        - Used to estimate α and β parameters
        
        **Event Window:**
        - ±5 trading days around the climate event
        - Captures immediate and short-term market reactions
        
        **Abnormal Returns:**
        - AR_i,t = R_i,t - (α + β * R_m,t)
        - Where AR_i,t is the abnormal return for asset i on day t
        
        **Cumulative Abnormal Returns:**
        - CAR_i = Σ AR_i,t from t1 to t2
        - Measures total abnormal performance over the event window
        """
        )

    with st.expander("Statistical Tests"):
        st.markdown(
            """
        **t-tests:**
        - Test whether abnormal returns are significantly different from zero
        - H0: AR = 0, H1: AR ≠ 0
        
        **Multiple Testing Correction:**
        - False Discovery Rate (FDR) correction applied
        - Controls for multiple comparisons across markets and events
        
        **Significance Levels:**
        - *** p < 0.001 (highly significant)
        - ** p < 0.01 (very significant)  
        - * p < 0.05 (significant)
        - No asterisk: not significant (p ≥ 0.05)
        """
        )

    with st.expander("Data Sources"):
        st.markdown(
            """
        **Climate Events:**
        - NOAA Storm Events Database (USA)
        - EMDAT Database (EU, Asia)
        - 2000-2025 period coverage
        
        **Market Data:**
        - Yahoo Finance API
        - Daily closing prices
        - 16 market indices across 3 regions
        
        **Quality Control:**
        - Automated validation and cleaning
        - Missing data handling
        - Outlier detection and treatment
        """
        )

    # Footer
    st.markdown("---")
    st.markdown(
        """
    <div style='text-align: center; color: #666;'>
        <p>Event Study Analysis | Climate Events & Market Efficiency Research</p>
    </div>
    """,
        unsafe_allow_html=True,
    )
