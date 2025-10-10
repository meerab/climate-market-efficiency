"""
Overview Page - Climate Events Dashboard
=======================================

This page provides the main dashboard overview with executive summary,
real-time market data, and key metrics.
"""

import os
import sys
from datetime import datetime

import pandas as pd
import streamlit as st

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.data_loader import (
    get_current_prices,
    load_asia_analysis,
    load_enhanced_analysis,
    load_market_summary,
    load_regional_data,
)
from utils.visualizations import (
    create_info_box,
    create_loading_spinner,
    create_metric_card,
    create_price_chart,
)


def show_overview():
    """Display the overview page."""

    st.markdown(
        '<h1 class="sub-header">🏠 Dashboard Overview</h1>', unsafe_allow_html=True
    )

    # Research Summary
    st.markdown(
        """
    <div style="background: linear-gradient(135deg, #e3f2fd 0%, #f3e5f5 100%); 
                padding: 1.5rem; border-radius: 12px; margin-bottom: 2rem; 
                border-left: 4px solid #667eea;">
        <h4 style="margin: 0 0 1rem 0; color: #2c3e50;">🔬 Research Overview</h4>
        <p style="margin: 0; color: #6c757d; line-height: 1.6;">
            This dashboard presents findings from a comprehensive event study analysis examining market reactions to climate events across global markets (2000-2025). 
            The research analyzes 250+ high-severity climate events and their impact on 16 market indices across USA, EU, and Asia regions.
        </p>
    </div>
    """,
        unsafe_allow_html=True,
    )

    # Key Findings
    st.markdown('<h1 class="sub-header">📊 Key Findings</h1>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            """
        **Market Reactions:**
        - **US Energy (XLE)**: -6 bps (p<0.001) - Significant negative reaction
        - **EU Markets**: +3 to +6 bps (p<0.001) - Small positive reactions  
        - **Asian Markets**: Heterogeneous responses across countries
        """
        )

    with col2:
        st.markdown(
            """
        **Research Scope:**
        - **Events**: 250+ high-severity climate events (2000-2025)
        - **Markets**: 16 indices across USA, EU, and Asia
        - **Methodology**: Event study following MacKinlay (1997)
        - **Data Sources**: NOAA (USA), EMDAT (EU/Asia)
        """
        )

    st.markdown("---")

    # Real-time Market Data
    st.markdown(
        '<h1 class="sub-header">📈 Real-time Market Data</h1>', unsafe_allow_html=True
    )

    # Market data note
    st.markdown(
        """
    <div style="background: linear-gradient(135deg, #e8f5e8 0%, #f1f8e9 100%); 
                padding: 0.75rem; border-radius: 8px; margin-bottom: 1.5rem; 
                border-left: 4px solid #4caf50;">
        <span style="color: #2e7d32; font-weight: 500;">📊 Market Data</span>
        <span style="color: #6c757d; font-size: 0.9rem; margin-left: 1rem;">Current market prices and performance</span>
    </div>
    """,
        unsafe_allow_html=True,
    )

    # Load market summary
    market_summary = load_market_summary()
    all_symbols = (
        market_summary["us_symbols"]
        + market_summary["eu_symbols"]
        + market_summary["asian_symbols"]
    )

    # Get current prices
    try:
        current_prices = get_current_prices(all_symbols)
    except Exception as e:
        st.warning(f"Unable to load live market data: {str(e)}")
        # Fallback to sample data
        current_prices = {}
        for symbol in all_symbols:
            current_prices[symbol] = {
                "current_price": 100.0,
                "change_percent": 0.0,
                "name": symbol,
            }

    # Display market data in tabs
    tab1, tab2, tab3 = st.tabs(["🇺🇸 US Markets", "🇪🇺 EU Markets", "🌏 Asian Markets"])

    with tab1:
        st.subheader("US Market Indices")
        us_symbols = market_summary["us_symbols"]

        # Create columns for US markets
        cols = st.columns(len(us_symbols))
        for i, symbol in enumerate(us_symbols):
            with cols[i]:
                if symbol in current_prices:
                    data = current_prices[symbol]
                    create_metric_card(
                        title=f"{symbol}",
                        value=f"${data['current_price']:.2f}",
                        delta=f"{data['change_percent']:.2f}%",
                        delta_color="normal"
                        if data["change_percent"] >= 0
                        else "inverse",
                        icon="🇺🇸" if symbol in ["XLE", "SPY", "QQQ"] else "📊",
                    )

    with tab2:
        st.subheader("EU Market Indices")
        eu_symbols = market_summary["eu_symbols"]

        # Create columns for EU markets
        cols = st.columns(len(eu_symbols))
        for i, symbol in enumerate(eu_symbols):
            with cols[i]:
                if symbol in current_prices:
                    data = current_prices[symbol]
                    create_metric_card(
                        title=f"{symbol}",
                        value=f"${data['current_price']:.2f}",
                        delta=f"{data['change_percent']:.2f}%",
                        delta_color="normal"
                        if data["change_percent"] >= 0
                        else "inverse",
                        icon="🇪🇺",
                    )

    with tab3:
        st.subheader("Asian Market Indices")
        asian_symbols = market_summary["asian_symbols"]

        # Create columns for Asian markets (show first 6)
        display_symbols = asian_symbols[:6]
        cols = st.columns(len(display_symbols))
        for i, symbol in enumerate(display_symbols):
            with cols[i]:
                if symbol in current_prices:
                    data = current_prices[symbol]
                    create_metric_card(
                        title=f"{symbol}",
                        value=f"${data['current_price']:.2f}",
                        delta=f"{data['change_percent']:.2f}%",
                        delta_color="normal"
                        if data["change_percent"] >= 0
                        else "inverse",
                        icon="🌏",
                    )

        if len(asian_symbols) > 6:
            st.info(
                f"Showing 6 of {len(asian_symbols)} Asian market indices. Use the Regional Comparison page for full analysis."
            )

    st.markdown("---")

    # Research Statistics
    st.markdown(
        '<h1 class="sub-header">📊 Research Statistics</h1>', unsafe_allow_html=True
    )

    # Load analysis data
    enhanced_analysis = load_enhanced_analysis()
    regional_data = load_regional_data()

    col1, col2, col3 = st.columns(3)

    with col1:
        total_events = enhanced_analysis.get("summary", {}).get("total_events", 0)
        create_metric_card(
            title="Climate Events",
            value=f"{total_events:,}",
            delta="2000-2025",
            icon="🌪️",
        )

    with col2:
        total_symbols = market_summary.get("total_symbols", 0)
        create_metric_card(
            title="Market Indices",
            value=f"{total_symbols}",
            delta="Global Coverage",
            icon="📈",
        )

    with col3:
        regions = len(regional_data)
        create_metric_card(
            title="Regions", value=f"{regions}", delta="USA, EU, Asia", icon="🌍"
        )

    st.markdown("---")

    # Regional Summary
    st.markdown(
        '<h1 class="sub-header">🌍 Regional Coverage</h1>', unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            f"""
        **🇺🇸 United States**
        - Events: {regional_data['usa']['events']:,}
        - Markets: {len(regional_data['usa']['markets'])}
        - Source: NOAA
        """
        )

    with col2:
        st.markdown(
            f"""
        **🇪🇺 European Union**
        - Events: {regional_data['eu']['events']:,}
        - Markets: {len(regional_data['eu']['markets'])}
        - Source: EMDAT
        """
        )

    with col3:
        st.markdown(
            f"""
        **🌏 Asia**
        - Events: {regional_data['asia']['events']:,}
        - Markets: {len(regional_data['asia']['markets'])}
        - Source: EMDAT
        """
        )

    st.markdown("---")

    # Navigation
    st.markdown(
        '<h1 class="sub-header">🚀 Explore the Research</h1>', unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
        **📊 Event Study Analysis**
        - Abnormal returns & statistical tests
        - Market reaction patterns
        """
        )

    with col2:
        st.markdown(
            """
        **🌪️ Climate Events**
        - Event timeline & severity analysis
        - Regional event patterns
        """
        )

    with col3:
        st.markdown(
            """
        **🌍 Regional Comparison**
        - Cross-regional market analysis
        - Correlation studies
        """
        )

    # Footer
    st.markdown("---")
    st.markdown(
        """
    <div style='text-align: center; color: #666; padding: 2rem 0;'>
        <p><strong>Climate Events & Market Efficiency Research</strong> | 2000-2025</p>
    </div>
    """,
        unsafe_allow_html=True,
    )
