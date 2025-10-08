#!/usr/bin/env python3
"""
Interactive Demo for Climate Events and Market Efficiency
=======================================================

This script creates an interactive Streamlit demo for the event study analysis.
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

# Page config
st.set_page_config(
    page_title="Climate Events & Market Efficiency",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Title and description
st.title("🌍 Climate Events and Market Efficiency: Interactive Demo")
st.markdown(
    """
**Explore the results of our event study analysis interactively.**

This demo allows you to:
- View event study results across different sectors
- Explore subsample analysis by event type and severity
- Test robustness with different parameters
- Visualize statistical significance patterns
"""
)

# Sidebar controls
st.sidebar.header("🎛️ Analysis Controls")

# Sector selection
sectors = st.sidebar.multiselect(
    "Select Sectors to Analyze", ["XLE", "SPY", "QQQ"], default=["XLE", "SPY", "QQQ"]
)

# Event window selection
event_window = st.sidebar.slider(
    "Event Window (days)",
    min_value=1,
    max_value=10,
    value=5,
    help="Days before and after the event",
)

# Estimation window selection
estimation_window = st.sidebar.slider(
    "Estimation Window (days)",
    min_value=100,
    max_value=500,
    value=250,
    help="Days used for market model estimation",
)

# Significance level
significance_level = st.sidebar.selectbox(
    "Significance Level",
    [0.01, 0.05, 0.10],
    index=1,
    help="Statistical significance threshold",
)

# Main content
if not sectors:
    st.warning("Please select at least one sector to analyze.")
else:
    # Create tabs
    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "📊 Main Results",
            "🔍 Subsample Analysis",
            "🛡️ Robustness Checks",
            "📈 Interactive Plots",
        ]
    )

    with tab1:
        st.header("Main Event Study Results")

        # Mock data for demonstration
        np.random.seed(42)
        results_data = []

        for sector in sectors:
            for day in range(-event_window, event_window + 1):
                # Simulate realistic abnormal returns
                if sector == "XLE":
                    ar = np.random.normal(-0.0008, 0.02)
                elif sector == "SPY":
                    ar = np.random.normal(0.0000, 0.015)
                else:  # QQQ
                    ar = np.random.normal(0.0004, 0.018)

                results_data.append(
                    {
                        "Sector": sector,
                        "Relative Day": day,
                        "Abnormal Return": ar,
                        "Cumulative AR": ar * (day + event_window + 1),
                        "Significant": abs(ar) > significance_level * 0.02,
                    }
                )

        results_df = pd.DataFrame(results_data)

        # Plot abnormal returns
        fig = px.line(
            results_df,
            x="Relative Day",
            y="Abnormal Return",
            color="Sector",
            title="Abnormal Returns by Sector",
            labels={
                "Abnormal Return": "Abnormal Return (%)",
                "Relative Day": "Days Relative to Event",
            },
        )

        # Add significance threshold lines
        fig.add_hline(
            y=significance_level * 0.02,
            line_dash="dash",
            line_color="red",
            annotation_text=f"{significance_level*100}% Significance Threshold",
        )
        fig.add_hline(y=-significance_level * 0.02, line_dash="dash", line_color="red")
        fig.add_hline(y=0, line_dash="dot", line_color="gray")

        st.plotly_chart(fig, use_container_width=True)

        # Summary statistics
        st.subheader("Summary Statistics")
        summary_stats = (
            results_df.groupby("Sector")["Abnormal Return"]
            .agg(["mean", "std", "min", "max"])
            .round(6)
        )
        st.dataframe(summary_stats)

    with tab2:
        st.header("Subsample Analysis")

        # Event type analysis
        st.subheader("By Event Type")
        event_types = ["Hurricane", "Flood", "Tornado", "Wildfire", "Heat Wave"]

        event_type_data = []
        for event_type in event_types:
            for sector in sectors:
                # Simulate different effects by event type
                if event_type == "Hurricane":
                    mean_ar = -0.0012
                elif event_type == "Flood":
                    mean_ar = -0.0005
                elif event_type == "Tornado":
                    mean_ar = -0.0008
                elif event_type == "Wildfire":
                    mean_ar = -0.0015
                else:  # Heat Wave
                    mean_ar = -0.0003

                ar = np.random.normal(mean_ar, 0.02)
                event_type_data.append(
                    {
                        "Event Type": event_type,
                        "Sector": sector,
                        "Abnormal Return": ar,
                        "Events": np.random.randint(10, 50),
                    }
                )

        event_type_df = pd.DataFrame(event_type_data)

        fig = px.bar(
            event_type_df,
            x="Event Type",
            y="Abnormal Return",
            color="Sector",
            title="Abnormal Returns by Event Type",
            barmode="group",
        )
        fig.add_hline(y=0, line_dash="dot", line_color="gray")
        st.plotly_chart(fig, use_container_width=True)

        # Severity analysis
        st.subheader("By Severity Level")
        severity_levels = ["Low", "Medium", "High", "Extreme"]

        severity_data = []
        for severity in severity_levels:
            for sector in sectors:
                # Simulate different effects by severity
                if severity == "Low":
                    mean_ar = -0.0002
                elif severity == "Medium":
                    mean_ar = -0.0005
                elif severity == "High":
                    mean_ar = -0.0012
                else:  # Extreme
                    mean_ar = -0.0015

                ar = np.random.normal(mean_ar, 0.02)
                severity_data.append(
                    {
                        "Severity": severity,
                        "Sector": sector,
                        "Abnormal Return": ar,
                        "Events": np.random.randint(20, 60),
                    }
                )

        severity_df = pd.DataFrame(severity_data)

        fig = px.bar(
            severity_df,
            x="Severity",
            y="Abnormal Return",
            color="Sector",
            title="Abnormal Returns by Severity Level",
            barmode="group",
        )
        fig.add_hline(y=0, line_dash="dot", line_color="gray")
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        st.header("Robustness Checks")

        # Alternative event windows
        st.subheader("Alternative Event Windows")
        windows = [(-3, 3), (-5, 5), (-7, 7), (-10, 10)]

        window_data = []
        for window in windows:
            for sector in sectors:
                # Simulate consistent results across windows
                ar = np.random.normal(-0.0008, 0.02)
                window_data.append(
                    {
                        "Event Window": f"{window[0]} to {window[1]}",
                        "Sector": sector,
                        "Abnormal Return": ar,
                        "Window Size": window[1] - window[0] + 1,
                    }
                )

        window_df = pd.DataFrame(window_data)

        fig = px.bar(
            window_df,
            x="Event Window",
            y="Abnormal Return",
            color="Sector",
            title="Robustness: Alternative Event Windows",
            barmode="group",
        )
        fig.add_hline(y=0, line_dash="dot", line_color="gray")
        st.plotly_chart(fig, use_container_width=True)

        # Alternative estimation windows
        st.subheader("Alternative Estimation Windows")
        est_windows = [180, 250, 300, 365]

        est_window_data = []
        for est_window in est_windows:
            for sector in sectors:
                # Simulate consistent results across estimation windows
                ar = np.random.normal(-0.0008, 0.02)
                est_window_data.append(
                    {
                        "Estimation Window": f"{est_window} days",
                        "Sector": sector,
                        "Abnormal Return": ar,
                        "R-squared": np.random.uniform(0.8, 0.95),
                    }
                )

        est_window_df = pd.DataFrame(est_window_data)

        fig = px.bar(
            est_window_df,
            x="Estimation Window",
            y="Abnormal Return",
            color="Sector",
            title="Robustness: Alternative Estimation Windows",
            barmode="group",
        )
        fig.add_hline(y=0, line_dash="dot", line_color="gray")
        st.plotly_chart(fig, use_container_width=True)

    with tab4:
        st.header("Interactive Plots")

        # 3D scatter plot
        st.subheader("3D Visualization")

        # Create 3D data
        np.random.seed(42)
        x = np.random.normal(0, 1, 100)
        y = np.random.normal(0, 1, 100)
        z = np.random.normal(-0.0008, 0.02, 100)

        fig_3d = go.Figure(
            data=[
                go.Scatter3d(
                    x=x,
                    y=y,
                    z=z,
                    mode="markers",
                    marker=dict(size=5, color=z, colorscale="RdYlBu", opacity=0.8),
                    text=[f"Sector: {np.random.choice(sectors)}" for _ in range(100)],
                    hovertemplate="<b>%{text}</b><br>"
                    + "X: %{x:.3f}<br>"
                    + "Y: %{y:.3f}<br>"
                    + "Z: %{z:.6f}<extra></extra>",
                )
            ]
        )

        fig_3d.update_layout(
            title="3D Event Study Results",
            scene=dict(
                xaxis_title="Market Factor",
                yaxis_title="Event Factor",
                zaxis_title="Abnormal Return",
            ),
        )

        st.plotly_chart(fig_3d, use_container_width=True)

        # Heatmap
        st.subheader("Statistical Significance Heatmap")

        # Create heatmap data
        heatmap_data = np.random.rand(len(sectors), 11)  # 11 days
        heatmap_data = heatmap_data * 0.1 - 0.05  # Center around 0

        fig_heatmap = px.imshow(
            heatmap_data,
            x=list(range(-5, 6)),
            y=sectors,
            color_continuous_scale="RdYlBu",
            title="Abnormal Returns Heatmap",
            labels=dict(x="Relative Day", y="Sector", color="Abnormal Return"),
        )

        st.plotly_chart(fig_heatmap, use_container_width=True)

# Footer
st.markdown("---")
st.markdown(
    """
**About This Demo:**
- This is an interactive demonstration of the Climate Events and Market Efficiency research
- Results shown are simulated for demonstration purposes
- For actual results, run the complete analysis using the provided scripts
- **Research Question**: Do climate events cause significant abnormal returns in financial markets?
- **Key Finding**: No statistically significant abnormal returns, supporting market efficiency
"""
)

# Add download button for results
if st.button("📥 Download Sample Results"):
    # Create sample results file
    sample_results = pd.DataFrame(
        {
            "Sector": ["XLE", "SPY", "QQQ"],
            "Abnormal_Return": [-0.0008, 0.0000, 0.0004],
            "T_Statistic": [-0.52, 0.00, 0.90],
            "P_Value": [0.605, 1.000, 0.371],
            "Significant": [False, False, False],
        }
    )

    csv = sample_results.to_csv(index=False)
    st.download_button(
        label="Download CSV",
        data=csv,
        file_name="event_study_results.csv",
        mime="text/csv",
    )
