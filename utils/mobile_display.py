"""
Mobile-Responsive Market Display
===============================

This module provides mobile-friendly market data display with horizontal scrolling.
"""

import pandas as pd
import streamlit as st


def create_mobile_market_display(
    symbols_data: dict, title: str = "Market Data"
) -> None:
    """Create a mobile-responsive market display with horizontal scrolling."""

    st.markdown(f"### {title}")

    # Create horizontal scrollable container
    st.markdown(
        """
    <div style="overflow-x: auto; white-space: nowrap; padding: 1rem 0; margin-bottom: 1rem;">
        <div style="display: inline-flex; gap: 1rem; min-width: max-content;">
    """,
        unsafe_allow_html=True,
    )

    # Display each market in a card
    for symbol, data in symbols_data.items():
        change_color = "#28a745" if data["change_percent"] >= 0 else "#dc3545"
        change_icon = "📈" if data["change_percent"] >= 0 else "📉"

        st.markdown(
            f"""
        <div style="display: inline-block; min-width: 140px; text-align: center; 
                    background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%); 
                    padding: 1.2rem; border-radius: 12px; 
                    margin-right: 1rem; border: 1px solid #e9ecef;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
            <div style="font-weight: bold; color: #2c3e50; margin-bottom: 0.5rem; font-size: 1rem;">{symbol}</div>
            <div style="font-size: 1.3rem; color: #1f77b4; margin-bottom: 0.25rem; font-weight: 600;">
                ${data['current_price']:.2f}
            </div>
            <div style="font-size: 0.9rem; color: {change_color}; font-weight: 500;">
                {change_icon} {data['change_percent']:+.2f}%
            </div>
        </div>
        """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )


def create_responsive_columns(data_dict: dict, max_cols: int = 4) -> None:
    """Create responsive columns that adapt to screen size."""

    # For mobile, use horizontal scroll
    if len(data_dict) > max_cols:
        create_mobile_market_display(data_dict)
    else:
        # For desktop, use regular columns
        cols = st.columns(len(data_dict))
        for i, (symbol, data) in enumerate(data_dict.items()):
            with cols[i]:
                st.metric(
                    label=symbol,
                    value=f"${data['current_price']:.2f}",
                    delta=f"{data['change_percent']:.2f}%",
                )
