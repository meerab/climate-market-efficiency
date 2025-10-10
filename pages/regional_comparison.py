"""
Regional Comparison Page - Climate Events Dashboard
=================================================

This page provides cross-regional analysis including market correlations,
regional event impacts, and comparative performance metrics.
"""

import os
import sys
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.data_loader import (
    load_event_study_results,
    load_historical_market_data,
    load_market_summary,
    load_regional_data,
)
from utils.visualizations import (
    create_correlation_heatmap,
    create_download_button,
    create_info_box,
    create_loading_spinner,
    create_metric_card,
    create_price_chart,
)


def show_regional_comparison():
    """Display the regional comparison page."""

    st.title("🌍 Regional Comparison")
    st.markdown("---")

    # Page description
    create_info_box(
        "Cross-Regional Analysis",
        "Compare market performance, correlations, and climate event impacts across USA, EU, and Asia regions. Analyze regional heterogeneity in market responses to climate events.",
    )

    # Load data
    with create_loading_spinner("Loading regional data..."):
        market_summary = load_market_summary()
        historical_data = load_historical_market_data()
        regional_data = load_regional_data()
        event_results = load_event_study_results()

    # Regional Overview
    st.header("📊 Regional Overview")

    # Create regional summary
    regional_summary = pd.DataFrame(
        [
            {
                "Region": "USA",
                "Events": regional_data["usa"]["events"],
                "Markets": len(regional_data["usa"]["markets"]),
                "Period": regional_data["usa"]["period"],
                "Description": regional_data["usa"]["description"],
            },
            {
                "Region": "EU",
                "Events": regional_data["eu"]["events"],
                "Markets": len(regional_data["eu"]["markets"]),
                "Period": regional_data["eu"]["period"],
                "Description": regional_data["eu"]["description"],
            },
            {
                "Region": "Asia",
                "Events": regional_data["asia"]["events"],
                "Markets": len(regional_data["asia"]["markets"]),
                "Period": regional_data["asia"]["period"],
                "Description": regional_data["asia"]["description"],
            },
        ]
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        # Events by region
        fig_events = px.bar(
            regional_summary,
            x="Region",
            y="Events",
            title="Climate Events by Region",
            color="Events",
            color_continuous_scale="Blues",
        )
        st.plotly_chart(fig_events, use_container_width=True)

    with col2:
        # Markets by region
        fig_markets = px.bar(
            regional_summary,
            x="Region",
            y="Markets",
            title="Market Coverage by Region",
            color="Markets",
            color_continuous_scale="Greens",
        )
        st.plotly_chart(fig_markets, use_container_width=True)

    with col3:
        # Regional summary table
        st.subheader("Regional Summary")
        st.dataframe(
            regional_summary[["Region", "Events", "Markets", "Period"]],
            use_container_width=True,
        )

    st.markdown("---")

    # Market Performance Comparison
    st.header("📈 Market Performance Comparison")

    # Get market symbols by region
    us_symbols = market_summary["us_symbols"]
    eu_symbols = market_summary["eu_symbols"]
    asian_symbols = market_summary["asian_symbols"]

    # Create performance comparison
    if historical_data and "full_period" in historical_data:
        market_data = historical_data["full_period"]

        # Calculate returns for each region
        regional_returns = {}

        # US markets
        us_data = market_data[[col for col in market_data.columns if col in us_symbols]]
        if not us_data.empty:
            us_returns = us_data.pct_change().dropna()
            regional_returns["USA"] = us_returns.mean(axis=1)

        # EU markets
        eu_data = market_data[[col for col in market_data.columns if col in eu_symbols]]
        if not eu_data.empty:
            eu_returns = eu_data.pct_change().dropna()
            regional_returns["EU"] = eu_returns.mean(axis=1)

        # Asian markets
        asian_data = market_data[
            [col for col in market_data.columns if col in asian_symbols]
        ]
        if not asian_data.empty:
            asian_returns = asian_data.pct_change().dropna()
            regional_returns["Asia"] = asian_returns.mean(axis=1)

        if regional_returns:
            # Create regional performance DataFrame
            regional_perf_df = pd.DataFrame(regional_returns)

            # Calculate cumulative returns
            cumulative_returns = (1 + regional_perf_df).cumprod()

            # Plot cumulative returns
            fig_cumulative = create_price_chart(
                cumulative_returns, "Cumulative Returns by Region", height=500
            )
            st.plotly_chart(fig_cumulative, use_container_width=True)

            # Regional performance metrics
            st.subheader("Regional Performance Metrics")

            col1, col2, col3 = st.columns(3)

            for i, (region, returns) in enumerate(regional_returns.items()):
                with [col1, col2, col3][i]:
                    annual_return = returns.mean() * 252 * 100  # Annualized return in %
                    annual_vol = (
                        returns.std() * np.sqrt(252) * 100
                    )  # Annualized volatility in %
                    sharpe_ratio = annual_return / annual_vol if annual_vol > 0 else 0

                    create_metric_card(
                        title=f"{region} Annual Return",
                        value=f"{annual_return:.2f}%",
                        delta=f"Vol: {annual_vol:.2f}%",
                    )

                    create_metric_card(
                        title=f"{region} Sharpe Ratio",
                        value=f"{sharpe_ratio:.2f}",
                        delta="Risk-adjusted return",
                    )

    st.markdown("---")

    # Market Correlations
    st.header("🔗 Market Correlations")

    if historical_data and "full_period" in historical_data:
        market_data = historical_data["full_period"]

        # Calculate correlations
        returns_data = market_data.pct_change().dropna()

        if not returns_data.empty:
            # Create correlation matrix
            correlation_matrix = returns_data.corr()

            # Plot correlation heatmap
            fig_corr = create_correlation_heatmap(
                correlation_matrix, "Market Correlation Matrix"
            )
            st.plotly_chart(fig_corr, use_container_width=True)

            # Regional correlation analysis
            st.subheader("Regional Correlation Analysis")

            # Calculate average correlations within and between regions
            us_cols = [col for col in correlation_matrix.columns if col in us_symbols]
            eu_cols = [col for col in correlation_matrix.columns if col in eu_symbols]
            asian_cols = [
                col for col in correlation_matrix.columns if col in asian_symbols
            ]

            correlation_summary = []

            # Within-region correlations
            if len(us_cols) > 1:
                us_corr = correlation_matrix.loc[us_cols, us_cols]
                us_avg_corr = us_corr.values[
                    np.triu_indices_from(us_corr.values, k=1)
                ].mean()
                correlation_summary.append(
                    {
                        "Region": "USA",
                        "Type": "Within-Region",
                        "Avg Correlation": us_avg_corr,
                    }
                )

            if len(eu_cols) > 1:
                eu_corr = correlation_matrix.loc[eu_cols, eu_cols]
                eu_avg_corr = eu_corr.values[
                    np.triu_indices_from(eu_corr.values, k=1)
                ].mean()
                correlation_summary.append(
                    {
                        "Region": "EU",
                        "Type": "Within-Region",
                        "Avg Correlation": eu_avg_corr,
                    }
                )

            if len(asian_cols) > 1:
                asian_corr = correlation_matrix.loc[asian_cols, asian_cols]
                asian_avg_corr = asian_corr.values[
                    np.triu_indices_from(asian_corr.values, k=1)
                ].mean()
                correlation_summary.append(
                    {
                        "Region": "Asia",
                        "Type": "Within-Region",
                        "Avg Correlation": asian_avg_corr,
                    }
                )

            # Between-region correlations
            if us_cols and eu_cols:
                us_eu_corr = correlation_matrix.loc[us_cols, eu_cols]
                us_eu_avg_corr = us_eu_corr.values.mean()
                correlation_summary.append(
                    {
                        "Region": "USA-EU",
                        "Type": "Between-Region",
                        "Avg Correlation": us_eu_avg_corr,
                    }
                )

            if us_cols and asian_cols:
                us_asia_corr = correlation_matrix.loc[us_cols, asian_cols]
                us_asia_avg_corr = us_asia_corr.values.mean()
                correlation_summary.append(
                    {
                        "Region": "USA-Asia",
                        "Type": "Between-Region",
                        "Avg Correlation": us_asia_avg_corr,
                    }
                )

            if eu_cols and asian_cols:
                eu_asia_corr = correlation_matrix.loc[eu_cols, asian_cols]
                eu_asia_avg_corr = eu_asia_corr.values.mean()
                correlation_summary.append(
                    {
                        "Region": "EU-Asia",
                        "Type": "Between-Region",
                        "Avg Correlation": eu_asia_avg_corr,
                    }
                )

            if correlation_summary:
                corr_df = pd.DataFrame(correlation_summary)

                # Plot correlation comparison
                fig_corr_comp = px.bar(
                    corr_df,
                    x="Region",
                    y="Avg Correlation",
                    color="Type",
                    title="Average Correlations Within and Between Regions",
                    barmode="group",
                )
                st.plotly_chart(fig_corr_comp, use_container_width=True)

                # Correlation table
                st.dataframe(corr_df, use_container_width=True)

    st.markdown("---")

    # Event Impact Analysis
    st.header("⚡ Climate Event Impact Analysis")

    if not event_results.empty:
        st.subheader("Market Response to Climate Events by Region")

        # Group results by region
        regional_results = {}

        for symbol in event_results["symbol"].unique():
            symbol_data = event_results[event_results["symbol"] == symbol]

            # Determine region
            if symbol in us_symbols:
                region = "USA"
            elif symbol in eu_symbols:
                region = "EU"
            elif symbol in asian_symbols:
                region = "Asia"
            else:
                region = "Other"

            if region not in regional_results:
                regional_results[region] = []

            regional_results[region].append(
                {
                    "symbol": symbol,
                    "abnormal_return": symbol_data["abnormal_return"].iloc[0]
                    if "abnormal_return" in symbol_data.columns
                    else 0,
                    "t_statistic": symbol_data["t_statistic"].iloc[0]
                    if "t_statistic" in symbol_data.columns
                    else 0,
                    "p_value": symbol_data["p_value"].iloc[0]
                    if "p_value" in symbol_data.columns
                    else 1,
                }
            )

        # Create regional impact analysis
        regional_impact = []
        for region, results in regional_results.items():
            if results:
                avg_ar = np.mean([r["abnormal_return"] for r in results])
                avg_t_stat = np.mean([r["t_statistic"] for r in results])
                significant_count = sum(1 for r in results if r["p_value"] < 0.05)

                regional_impact.append(
                    {
                        "Region": region,
                        "Avg Abnormal Return (bps)": avg_ar * 10000,
                        "Avg t-statistic": avg_t_stat,
                        "Significant Results": significant_count,
                        "Total Markets": len(results),
                    }
                )

        if regional_impact:
            impact_df = pd.DataFrame(regional_impact)

            col1, col2 = st.columns(2)

            with col1:
                # Abnormal returns by region
                fig_ar = px.bar(
                    impact_df,
                    x="Region",
                    y="Avg Abnormal Return (bps)",
                    title="Average Abnormal Returns by Region",
                    color="Avg Abnormal Return (bps)",
                    color_continuous_scale="RdBu",
                    color_continuous_midpoint=0,
                )
                st.plotly_chart(fig_ar, use_container_width=True)

            with col2:
                # Significance by region
                fig_sig = px.bar(
                    impact_df,
                    x="Region",
                    y="Significant Results",
                    title="Significant Results by Region",
                    color="Significant Results",
                    color_continuous_scale="Greens",
                )
                st.plotly_chart(fig_sig, use_container_width=True)

            # Impact table
            st.subheader("Regional Impact Summary")
            st.dataframe(impact_df, use_container_width=True)

            # Download button
            create_download_button(
                impact_df,
                "regional_impact_analysis.csv",
                "Download Regional Impact Data",
            )

    st.markdown("---")

    # Regional Insights
    st.header("💡 Regional Insights")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            """
        **USA Market Characteristics:**
        - Largest event database (1.55M events)
        - Most comprehensive reporting
        - Energy sector (XLE) most sensitive
        - Significant negative reactions to climate events
        
        **EU Market Characteristics:**
        - Smaller event database (438 events)
        - Higher quality, significant events only
        - Generally positive market reactions
        - More resilient to climate shocks
        """
        )

    with col2:
        st.markdown(
            """
        **Asian Market Characteristics:**
        - Moderate event database (4,118 events)
        - Heterogeneous responses across countries
        - Japan: Generally positive reactions
        - China: Neutral to negative reactions
        - High regional diversity
        
        **Cross-Regional Patterns:**
        - Higher correlations within regions
        - Lower correlations between regions
        - Regional heterogeneity in climate sensitivity
        - Different market maturity levels
        """
        )

    # Footer
    st.markdown("---")
    st.markdown(
        """
    <div style='text-align: center; color: #666;'>
        <p>Regional Comparison | Climate Events & Market Efficiency Research</p>
    </div>
    """,
        unsafe_allow_html=True,
    )
