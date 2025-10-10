"""
Live Markets Page - Climate Events Dashboard
===========================================

This page provides real-time market monitoring with live data updates,
intraday charts, and market sentiment indicators.
"""

import os
import sys
import time
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.data_loader import load_market_summary
from utils.market_api import (
    get_historical_data,
    get_intraday_data,
    get_market_quotes,
    get_market_summary,
    get_sector_performance,
)
from utils.visualizations import (
    create_info_box,
    create_loading_spinner,
    create_metric_card,
    create_price_chart,
)


def show_live_markets():
    """Display the live markets page."""

    st.title("📈 Live Markets")
    st.markdown("---")

    # Page description
    create_info_box(
        "Real-time Market Monitoring",
        "Monitor live market data, track price movements, and analyze real-time market sentiment across global markets. Data updates automatically every minute.",
    )

    # Auto-refresh toggle
    col1, col2, col3 = st.columns([1, 1, 2])

    with col1:
        auto_refresh = st.checkbox("Auto-refresh", value=True)

    with col2:
        refresh_interval = st.selectbox(
            "Refresh interval:", ["30 seconds", "1 minute", "5 minutes"], index=1
        )

    with col3:
        if auto_refresh:
            st.info(f"🔄 Auto-refreshing every {refresh_interval}")
        else:
            st.info("⏸️ Auto-refresh disabled")

    # Market Summary
    st.header("📊 Market Summary")

    with create_loading_spinner("Loading market summary..."):
        market_summary_data = get_market_summary()

    # Display major indices
    col1, col2, col3, col4 = st.columns(4)

    indices = [
        ("sp500", "S&P 500", "^GSPC"),
        ("nasdaq", "NASDAQ", "^IXIC"),
        ("dow", "Dow Jones", "^DJI"),
        ("vix", "VIX", "^VIX"),
    ]

    for i, (key, name, symbol) in enumerate(indices):
        with [col1, col2, col3, col4][i]:
            if key in market_summary_data and market_summary_data[key]:
                data = market_summary_data[key]
                create_metric_card(
                    title=name,
                    value=f"{data.get('current_price', 0):.2f}",
                    delta=f"{data.get('change_percent', 0):.2f}%",
                    delta_color="normal"
                    if data.get("change_percent", 0) >= 0
                    else "inverse",
                )

    st.markdown("---")

    # Real-time Market Data
    st.header("💹 Real-time Market Data")

    # Load market summary for symbol lists
    market_summary = load_market_summary()
    all_symbols = (
        market_summary["us_symbols"]
        + market_summary["eu_symbols"]
        + market_summary["asian_symbols"]
    )

    # Market selection
    col1, col2 = st.columns([2, 1])

    with col1:
        selected_symbols = st.multiselect(
            "Select markets to monitor:",
            all_symbols,
            default=market_summary["us_symbols"][:6],  # Default to first 6 US markets
        )

    with col2:
        display_mode = st.selectbox(
            "Display mode:", ["Table", "Cards", "Charts"], index=1
        )

    if selected_symbols:
        # Get real-time quotes
        with create_loading_spinner("Loading real-time data..."):
            quotes = get_market_quotes(selected_symbols)

        if display_mode == "Table":
            # Table view
            st.subheader("Real-time Quotes")

            quotes_data = []
            for symbol, data in quotes.items():
                quotes_data.append(
                    {
                        "Symbol": symbol,
                        "Name": data.get("name", symbol),
                        "Price": f"${data.get('current_price', 0):.2f}",
                        "Change": f"{data.get('change', 0):.2f}",
                        "Change %": f"{data.get('change_percent', 0):.2f}%",
                        "Volume": f"{data.get('volume', 0):,}",
                        "Market Cap": f"${data.get('market_cap', 0):,}"
                        if data.get("market_cap", 0) > 0
                        else "N/A",
                    }
                )

            quotes_df = pd.DataFrame(quotes_data)
            st.dataframe(quotes_df, use_container_width=True)

        elif display_mode == "Cards":
            # Card view
            st.subheader("Market Cards")

            # Create columns for cards
            cols = st.columns(min(len(selected_symbols), 4))

            for i, symbol in enumerate(selected_symbols):
                with cols[i % 4]:
                    if symbol in quotes:
                        data = quotes[symbol]
                        create_metric_card(
                            title=f"{symbol}",
                            value=f"${data.get('current_price', 0):.2f}",
                            delta=f"{data.get('change_percent', 0):.2f}%",
                            delta_color="normal"
                            if data.get("change_percent", 0) >= 0
                            else "inverse",
                        )

                        # Additional info
                        st.caption(f"Volume: {data.get('volume', 0):,}")
                        st.caption(f"Sector: {data.get('sector', 'Unknown')}")

        elif display_mode == "Charts":
            # Chart view
            st.subheader("Price Charts")

            # Get historical data for charts
            with create_loading_spinner("Loading historical data for charts..."):
                historical_data = get_historical_data(selected_symbols, period="1mo")

            if historical_data:
                # Create price charts
                for symbol in selected_symbols:
                    if symbol in historical_data:
                        data = historical_data[symbol]

                        fig = create_price_chart(
                            data[["Close"]],
                            f"{symbol} - 1 Month Price Chart",
                            height=300,
                        )
                        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # Sector Performance
    st.header("🏭 Sector Performance")

    with create_loading_spinner("Loading sector performance..."):
        sector_perf = get_sector_performance()

    if sector_perf:
        # Create sector performance chart
        sector_df = pd.DataFrame(
            [
                {
                    "Sector": sector,
                    "Change %": data["change_percent"],
                    "Price": data["current_price"],
                }
                for sector, data in sector_perf.items()
            ]
        )

        col1, col2 = st.columns(2)

        with col1:
            # Bar chart
            fig_sector = px.bar(
                sector_df,
                x="Sector",
                y="Change %",
                title="Sector Performance Today",
                color="Change %",
                color_continuous_scale="RdYlGn",
                color_continuous_midpoint=0,
            )
            fig_sector.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig_sector, use_container_width=True)

        with col2:
            # Sector table
            st.subheader("Sector Details")
            st.dataframe(sector_df, use_container_width=True)

    st.markdown("---")

    # Intraday Analysis
    st.header("📊 Intraday Analysis")

    if selected_symbols:
        # Select symbol for intraday analysis
        selected_symbol = st.selectbox(
            "Select symbol for intraday analysis:", selected_symbols, index=0
        )

        if selected_symbol:
            # Get intraday data
            with create_loading_spinner(
                f"Loading intraday data for {selected_symbol}..."
            ):
                intraday_data = get_intraday_data(
                    selected_symbol, period="1d", interval="5m"
                )

            if not intraday_data.empty:
                # Create intraday chart
                fig_intraday = go.Figure()

                fig_intraday.add_trace(
                    go.Candlestick(
                        x=intraday_data.index,
                        open=intraday_data["Open"],
                        high=intraday_data["High"],
                        low=intraday_data["Low"],
                        close=intraday_data["Close"],
                        name=selected_symbol,
                    )
                )

                fig_intraday.update_layout(
                    title=f"{selected_symbol} - Intraday Chart (5-minute)",
                    xaxis_title="Time",
                    yaxis_title="Price",
                    height=500,
                )

                st.plotly_chart(fig_intraday, use_container_width=True)

                # Intraday statistics
                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    day_high = intraday_data["High"].max()
                    create_metric_card(
                        title="Day High", value=f"${day_high:.2f}", delta=""
                    )

                with col2:
                    day_low = intraday_data["Low"].min()
                    create_metric_card(
                        title="Day Low", value=f"${day_low:.2f}", delta=""
                    )

                with col3:
                    day_volume = intraday_data["Volume"].sum()
                    create_metric_card(
                        title="Day Volume", value=f"{day_volume:,}", delta=""
                    )

                with col4:
                    current_price = intraday_data["Close"].iloc[-1]
                    day_change = current_price - intraday_data["Open"].iloc[0]
                    day_change_pct = (day_change / intraday_data["Open"].iloc[0]) * 100
                    create_metric_card(
                        title="Day Change",
                        value=f"${day_change:.2f}",
                        delta=f"{day_change_pct:.2f}%",
                    )
            else:
                st.warning(f"No intraday data available for {selected_symbol}")

    st.markdown("---")

    # Market Sentiment
    st.header("😊 Market Sentiment")

    # Calculate market sentiment based on current data
    if quotes:
        positive_count = sum(
            1 for data in quotes.values() if data.get("change_percent", 0) > 0
        )
        total_count = len(quotes)
        sentiment_score = (
            (positive_count / total_count) * 100 if total_count > 0 else 50
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            create_metric_card(
                title="Market Sentiment",
                value=f"{sentiment_score:.1f}%",
                delta="Positive",
            )

        with col2:
            create_metric_card(
                title="Advancing Issues",
                value=f"{positive_count}/{total_count}",
                delta="Markets up today",
            )

        with col3:
            # Sentiment gauge
            fig_gauge = go.Figure(
                go.Indicator(
                    mode="gauge+number",
                    value=sentiment_score,
                    domain={"x": [0, 1], "y": [0, 1]},
                    title={"text": "Market Sentiment"},
                    gauge={
                        "axis": {"range": [None, 100]},
                        "bar": {"color": "darkblue"},
                        "steps": [
                            {"range": [0, 25], "color": "lightgray"},
                            {"range": [25, 50], "color": "yellow"},
                            {"range": [50, 75], "color": "lightgreen"},
                            {"range": [75, 100], "color": "green"},
                        ],
                        "threshold": {
                            "line": {"color": "red", "width": 4},
                            "thickness": 0.75,
                            "value": 90,
                        },
                    },
                )
            )

            fig_gauge.update_layout(height=300)
            st.plotly_chart(fig_gauge, use_container_width=True)

    # Auto-refresh logic
    if auto_refresh:
        # Convert refresh interval to seconds
        interval_map = {"30 seconds": 30, "1 minute": 60, "5 minutes": 300}

        refresh_seconds = interval_map.get(refresh_interval, 60)

        # Add refresh button
        if st.button("🔄 Refresh Now"):
            st.rerun()

        # Auto-refresh using JavaScript
        st.markdown(
            f"""
        <script>
        setTimeout(function(){{
            window.location.reload();
        }}, {refresh_seconds * 1000});
        </script>
        """,
            unsafe_allow_html=True,
        )

    # Footer
    st.markdown("---")
    st.markdown(
        f"""
    <div style='text-align: center; color: #666;'>
        <p>Live Markets | Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        <p>Data provided by Yahoo Finance API</p>
    </div>
    """,
        unsafe_allow_html=True,
    )
