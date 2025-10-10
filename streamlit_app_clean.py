#!/usr/bin/env python3
"""
Climate Events & Market Efficiency Dashboard
===========================================

A clean, production-ready Streamlit dashboard for analyzing climate events 
and their impact on global financial markets.
"""

import os
import sys

import streamlit as st

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Configure the page
st.set_page_config(
    page_title="Climate Events & Market Efficiency",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Simple CSS for clean styling
st.markdown(
    """
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
</style>
""",
    unsafe_allow_html=True,
)


def main():
    """Main dashboard application."""

    # Header
    st.markdown(
        '<h1 class="main-header">🌍 Climate Events & Market Efficiency Dashboard</h1>',
        unsafe_allow_html=True,
    )

    # Sidebar navigation
    st.sidebar.title("📊 Navigation")

    # Import pages with error handling
    try:
        from pages.climate_events import show_climate_events
        from pages.event_study import show_event_study
        from pages.live_markets import show_live_markets
        from pages.methodology import show_methodology
        from pages.overview import show_overview
        from pages.regional_comparison import show_regional_comparison

        # Navigation menu
        page = st.sidebar.selectbox(
            "Choose a page:",
            [
                "🏠 Overview",
                "📊 Event Study Analysis",
                "🌪️ Climate Events Explorer",
                "🌍 Regional Comparison",
                "📈 Live Markets",
                "📚 Methodology",
            ],
        )

        # Route to appropriate page
        if page == "🏠 Overview":
            show_overview()
        elif page == "📊 Event Study Analysis":
            show_event_study()
        elif page == "🌪️ Climate Events Explorer":
            show_climate_events()
        elif page == "🌍 Regional Comparison":
            show_regional_comparison()
        elif page == "📈 Live Markets":
            show_live_markets()
        elif page == "📚 Methodology":
            show_methodology()

    except ImportError as e:
        st.error(f"Error importing pages: {e}")
        st.info("Please ensure all page files exist in the pages/ directory")
    except Exception as e:
        st.error(f"Unexpected error: {e}")

    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Research Project**")
    st.sidebar.markdown("Climate Events and Market Efficiency")
    st.sidebar.markdown("Event Study Analysis (2000-2025)")


if __name__ == "__main__":
    main()
