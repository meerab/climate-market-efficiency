"""
Market Forecasting Module
========================

This module provides real-time market forecasting based on climate events
and historical market patterns.
"""

import random
from datetime import datetime, timedelta
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
import streamlit as st


@st.cache_data(ttl=300)  # Cache for 5 minutes
def generate_market_forecast(
    symbol: str, current_price: float, historical_data: Dict = None
) -> Dict:
    """Generate market forecast for a symbol based on climate events and patterns."""

    # Simulate forecasting based on various factors
    # In a real implementation, this would use machine learning models

    # Base volatility factors
    volatility_factors = {
        "SPY": 0.02,
        "QQQ": 0.025,
        "XLE": 0.035,  # US markets
        "VGK": 0.03,
        "EWU": 0.028,  # EU markets
        "EWJ": 0.025,
        "FXI": 0.04,
        "EWY": 0.03,  # Asian markets
    }

    base_volatility = volatility_factors.get(symbol, 0.03)

    # Climate event impact simulation
    climate_impact = random.uniform(-0.01, 0.01)  # ±1% impact

    # Market sentiment simulation
    sentiment = random.uniform(-0.005, 0.005)  # ±0.5% sentiment

    # Generate forecasts for next 5 days
    forecasts = []
    current = current_price

    for day in range(1, 6):
        # Daily change simulation
        daily_change = np.random.normal(0, base_volatility) + climate_impact + sentiment

        # Apply some mean reversion
        if abs(daily_change) > base_volatility * 2:
            daily_change *= 0.5

        # Calculate new price (avoid division by zero)
        if current > 0:
            new_price = current * (1 + daily_change)
        else:
            new_price = current_price * (1 + daily_change)
        forecasts.append(
            {
                "day": day,
                "price": round(new_price, 2),
                "change": round(daily_change * 100, 2),
                "confidence": max(
                    0.6, 1.0 - abs(daily_change) * 10
                ),  # Lower confidence for volatile predictions
            }
        )
        current = new_price

    # Calculate overall trend (avoid division by zero)
    if current_price > 0:
        trend = (forecasts[-1]["price"] - current_price) / current_price * 100
    else:
        trend = 0

    return {
        "symbol": symbol,
        "current_price": current_price,
        "forecasts": forecasts,
        "trend": round(trend, 2),
        "confidence": round(np.mean([f["confidence"] for f in forecasts]), 2),
        "volatility": round(base_volatility * 100, 2),
        "climate_impact": round(climate_impact * 100, 2),
        "sentiment": round(sentiment * 100, 2),
    }


@st.cache_data(ttl=300)
def get_market_forecasts(
    symbols: List[str], current_prices: Dict[str, Dict]
) -> Dict[str, Dict]:
    """Get forecasts for multiple market symbols."""
    forecasts = {}

    for symbol in symbols:
        if symbol in current_prices:
            current_price = current_prices[symbol]["current_price"]
            forecast = generate_market_forecast(symbol, current_price)
            forecasts[symbol] = forecast

    return forecasts


def create_forecast_chart(forecast_data: Dict) -> None:
    """Create a forecast chart for a symbol."""
    import plotly.graph_objects as go

    days = [0] + [f["day"] for f in forecast_data["forecasts"]]
    prices = [forecast_data["current_price"]] + [
        f["price"] for f in forecast_data["forecasts"]
    ]

    fig = go.Figure()

    # Current price
    fig.add_trace(
        go.Scatter(
            x=[0],
            y=[forecast_data["current_price"]],
            mode="markers",
            marker=dict(size=10, color="blue"),
            name="Current Price",
            hovertemplate=f'Current: ${forecast_data["current_price"]:.2f}<extra></extra>',
        )
    )

    # Forecast line
    fig.add_trace(
        go.Scatter(
            x=days[1:],
            y=prices[1:],
            mode="lines+markers",
            line=dict(color="red", dash="dash"),
            marker=dict(size=8),
            name="Forecast",
            hovertemplate="Day %{x}: $%{y:.2f}<extra></extra>",
        )
    )

    # Confidence interval (simplified)
    upper_bound = [p * 1.02 for p in prices[1:]]
    lower_bound = [p * 0.98 for p in prices[1:]]

    fig.add_trace(
        go.Scatter(
            x=days[1:],
            y=upper_bound,
            mode="lines",
            line=dict(width=0),
            showlegend=False,
            hoverinfo="skip",
        )
    )

    fig.add_trace(
        go.Scatter(
            x=days[1:],
            y=lower_bound,
            mode="lines",
            line=dict(width=0),
            fill="tonexty",
            fillcolor="rgba(255,0,0,0.1)",
            name="Confidence Interval",
            hoverinfo="skip",
        )
    )

    fig.update_layout(
        title=f"{forecast_data['symbol']} Price Forecast (5 Days)",
        xaxis_title="Days Ahead",
        yaxis_title="Price ($)",
        hovermode="x unified",
        height=300,
    )

    st.plotly_chart(fig, use_container_width=True)


def display_forecast_summary(forecast_data: Dict) -> None:
    """Display forecast summary for a symbol."""
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="5-Day Trend",
            value=f"{forecast_data['trend']:+.2f}%",
            delta=f"Confidence: {forecast_data['confidence']:.0%}",
        )

    with col2:
        st.metric(
            label="Predicted Price",
            value=f"${forecast_data['forecasts'][-1]['price']:.2f}",
            delta=f"Day 5",
        )

    with col3:
        st.metric(
            label="Volatility",
            value=f"{forecast_data['volatility']:.2f}%",
            delta="Expected",
        )

    with col4:
        st.metric(
            label="Climate Impact",
            value=f"{forecast_data['climate_impact']:+.2f}%",
            delta="Estimated",
        )
