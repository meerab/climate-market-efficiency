"""
Visualization Components for Climate Events Dashboard
===================================================

This module provides reusable visualization components for the dashboard.
"""

from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots


def create_metric_card(
    title: str,
    value: str,
    delta: str = None,
    delta_color: str = "normal",
    icon: str = "📊",
) -> None:
    """Create an enhanced metric card display."""
    st.markdown(
        f"""
    <div class="metric-card">
        <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
            <span style="font-size: 1.5rem; margin-right: 0.5rem;">{icon}</span>
            <h4 style="margin: 0; color: #2c3e50; font-family: 'Inter', sans-serif;">{title}</h4>
        </div>
        <div style="font-size: 2rem; font-weight: 700; color: #1f77b4; margin-bottom: 0.25rem;">
            {value}
        </div>
        {f'<div style="font-size: 0.9rem; color: {"#28a745" if delta_color == "normal" else "#dc3545"}; font-weight: 500;">{delta}</div>' if delta else ''}
    </div>
    """,
        unsafe_allow_html=True,
    )


def create_price_chart(
    data: pd.DataFrame, title: str = "Price Chart", height: int = 400
) -> go.Figure:
    """Create an interactive price chart."""
    fig = go.Figure()

    for column in data.columns:
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=data[column],
                mode="lines",
                name=column,
                line=dict(width=2),
            )
        )

    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Price",
        height=height,
        hovermode="x unified",
        showlegend=True,
    )

    return fig


def create_abnormal_returns_chart(
    ar_data: pd.DataFrame, title: str = "Abnormal Returns"
) -> go.Figure:
    """Create abnormal returns event study chart."""
    fig = go.Figure()

    for column in ar_data.columns:
        fig.add_trace(
            go.Scatter(
                x=ar_data.index,
                y=ar_data[column],
                mode="lines+markers",
                name=column,
                line=dict(width=2),
                marker=dict(size=6),
            )
        )

    # Add zero line
    fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)

    fig.update_layout(
        title=title,
        xaxis_title="Days Relative to Event",
        yaxis_title="Abnormal Return (bps)",
        height=500,
        hovermode="x unified",
        showlegend=True,
    )

    return fig


def create_correlation_heatmap(
    data: pd.DataFrame, title: str = "Correlation Matrix"
) -> go.Figure:
    """Create correlation heatmap."""
    corr_matrix = data.corr()

    fig = go.Figure(
        data=go.Heatmap(
            z=corr_matrix.values,
            x=corr_matrix.columns,
            y=corr_matrix.index,
            colorscale="RdBu",
            zmid=0,
            text=np.round(corr_matrix.values, 2),
            texttemplate="%{text}",
            textfont={"size": 10},
            hoverongaps=False,
        )
    )

    fig.update_layout(title=title, height=500, xaxis_title="", yaxis_title="")

    return fig


def create_event_timeline(
    events: pd.DataFrame, title: str = "Climate Events Timeline"
) -> go.Figure:
    """Create timeline of climate events."""
    fig = go.Figure()

    # Group by event type for different colors
    event_types = (
        events["event_type"].unique() if "event_type" in events.columns else ["Event"]
    )
    colors = px.colors.qualitative.Set3

    for i, event_type in enumerate(event_types):
        if "event_type" in events.columns:
            type_events = events[events["event_type"] == event_type]
        else:
            type_events = events

        fig.add_trace(
            go.Scatter(
                x=type_events["date"]
                if "date" in type_events.columns
                else type_events.index,
                y=[i] * len(type_events),
                mode="markers",
                name=event_type,
                marker=dict(size=8, color=colors[i % len(colors)], opacity=0.7),
                text=type_events.get("description", ""),
                hovertemplate="%{text}<br>Date: %{x}<extra></extra>",
            )
        )

    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Event Type",
        height=400,
        showlegend=True,
    )

    return fig


def create_severity_distribution(
    events: pd.DataFrame, title: str = "Event Severity Distribution"
) -> go.Figure:
    """Create severity distribution chart."""
    if "severity_score" not in events.columns:
        st.warning("Severity score column not found in data")
        return go.Figure()

    fig = go.Figure()

    # Histogram
    fig.add_trace(
        go.Histogram(
            x=events["severity_score"],
            nbinsx=20,
            name="Severity Distribution",
            opacity=0.7,
        )
    )

    fig.update_layout(
        title=title, xaxis_title="Severity Score", yaxis_title="Frequency", height=400
    )

    return fig


def create_regional_comparison(
    data: Dict, title: str = "Regional Comparison"
) -> go.Figure:
    """Create regional comparison chart."""
    regions = list(data.keys())
    metrics = ["events", "markets", "period_years"]

    fig = make_subplots(
        rows=1,
        cols=len(metrics),
        subplot_titles=[metric.replace("_", " ").title() for metric in metrics],
    )

    for i, metric in enumerate(metrics):
        values = [data[region].get(metric, 0) for region in regions]
        fig.add_trace(
            go.Bar(x=regions, y=values, name=metric, showlegend=False), row=1, col=i + 1
        )

    fig.update_layout(title=title, height=400, showlegend=False)

    return fig


def create_market_performance_table(data: pd.DataFrame) -> None:
    """Create a formatted market performance table."""
    st.dataframe(data, use_container_width=True, height=400)


def create_download_button(
    data: pd.DataFrame, filename: str, label: str = "Download Data"
) -> None:
    """Create a download button for data."""
    csv = data.to_csv(index=True)
    st.download_button(label=label, data=csv, file_name=filename, mime="text/csv")


def create_info_box(title: str, content: str, icon: str = "ℹ️") -> None:
    """Create an enhanced informational box."""
    st.markdown(
        f"""
    <div class="info-box">
        <div style="display: flex; align-items: center; margin-bottom: 0.75rem;">
            <span style="font-size: 1.25rem; margin-right: 0.5rem;">{icon}</span>
            <h4 style="margin: 0; color: #1976d2; font-family: 'Inter', sans-serif;">{title}</h4>
        </div>
        <p style="margin: 0; color: #2c3e50; line-height: 1.5;">{content}</p>
    </div>
    """,
        unsafe_allow_html=True,
    )


def create_warning_box(title: str, content: str) -> None:
    """Create an enhanced warning box."""
    st.markdown(
        f"""
    <div class="warning-box">
        <div style="display: flex; align-items: center; margin-bottom: 0.75rem;">
            <span style="font-size: 1.25rem; margin-right: 0.5rem;">⚠️</span>
            <h4 style="margin: 0; color: #f57c00; font-family: 'Inter', sans-serif;">{title}</h4>
        </div>
        <p style="margin: 0; color: #2c3e50; line-height: 1.5;">{content}</p>
    </div>
    """,
        unsafe_allow_html=True,
    )


def create_success_box(title: str, content: str) -> None:
    """Create an enhanced success box."""
    st.markdown(
        f"""
    <div class="success-box">
        <div style="display: flex; align-items: center; margin-bottom: 0.75rem;">
            <span style="font-size: 1.25rem; margin-right: 0.5rem;">✅</span>
            <h4 style="margin: 0; color: #388e3c; font-family: 'Inter', sans-serif;">{title}</h4>
        </div>
        <p style="margin: 0; color: #2c3e50; line-height: 1.5;">{content}</p>
    </div>
    """,
        unsafe_allow_html=True,
    )


def create_error_box(title: str, content: str) -> None:
    """Create an enhanced error box."""
    st.markdown(
        f"""
    <div style="background: linear-gradient(135deg, #ffebee 0%, #fce4ec 100%);
                border: 1px solid #f8bbd9; border-radius: 12px; padding: 1.5rem; margin: 1rem 0;
                box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);">
        <div style="display: flex; align-items: center; margin-bottom: 0.75rem;">
            <span style="font-size: 1.25rem; margin-right: 0.5rem;">❌</span>
            <h4 style="margin: 0; color: #d32f2f; font-family: 'Inter', sans-serif;">{title}</h4>
        </div>
        <p style="margin: 0; color: #2c3e50; line-height: 1.5;">{content}</p>
    </div>
    """,
        unsafe_allow_html=True,
    )


def create_loading_spinner(text: str = "Loading..."):
    """Create a loading spinner context manager."""
    return st.spinner(text)


def create_progress_bar(value: int, max_value: int, label: str = "Progress"):
    """Create a progress bar."""
    progress = value / max_value
    st.progress(progress, text=f"{label}: {value}/{max_value}")


def create_sidebar_filters(data: pd.DataFrame, columns: List[str]) -> Dict:
    """Create sidebar filters for data."""
    filters = {}

    for column in columns:
        if column in data.columns:
            if data[column].dtype == "object":
                # Categorical filter
                unique_values = data[column].unique()
                selected = st.sidebar.multiselect(
                    f"Filter by {column}", unique_values, default=unique_values
                )
                filters[column] = selected
            else:
                # Numerical filter
                min_val = float(data[column].min())
                max_val = float(data[column].max())
                range_val = st.sidebar.slider(
                    f"Filter by {column}", min_val, max_val, (min_val, max_val)
                )
                filters[column] = range_val

    return filters


def apply_filters(data: pd.DataFrame, filters: Dict) -> pd.DataFrame:
    """Apply filters to data."""
    filtered_data = data.copy()

    for column, filter_value in filters.items():
        if column in filtered_data.columns:
            if isinstance(filter_value, list):
                # Categorical filter
                filtered_data = filtered_data[filtered_data[column].isin(filter_value)]
            elif isinstance(filter_value, tuple):
                # Numerical range filter
                min_val, max_val = filter_value
                filtered_data = filtered_data[
                    (filtered_data[column] >= min_val)
                    & (filtered_data[column] <= max_val)
                ]

    return filtered_data
