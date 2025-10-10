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
    menu_items={"Get Help": None, "Report a bug": None, "About": None},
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
    
    /* Hide default Streamlit sidebar texts */
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div[data-testid="stSidebarNav"] {display:none;}
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div[data-testid="stSidebarNav"] > div {display:none;}
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div[data-testid="stSidebarNav"] > div > div {display:none;}
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div[data-testid="stSidebarNav"] > div > div > div {display:none;}
    
    /* Hide specific sidebar text elements */
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div[data-testid="stSidebarNav"] > div > div > div > div[data-testid="stSidebarNavLink"] {display:none;}
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div[data-testid="stSidebarNav"] > div > div > div > div[data-testid="stSidebarNavLink"] > div {display:none;}
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div[data-testid="stSidebarNav"] > div > div > div > div[data-testid="stSidebarNavLink"] > div > div {display:none;}
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div[data-testid="stSidebarNav"] > div > div > div > div[data-testid="stSidebarNavLink"] > div > div > div {display:none;}
    
    /* Hide any text that contains the specific words */
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div:contains("streamlit app") {display:none;}
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div:contains("climate events") {display:none;}
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div:contains("event study") {display:none;}
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div:contains("live markets") {display:none;}
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div:contains("methodology") {display:none;}
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div:contains("overview") {display:none;}
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div:contains("regional comparison") {display:none;}
    
    /* More aggressive hiding of sidebar navigation */
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div[data-testid="stSidebarNav"] {display:none !important;}
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div[data-testid="stSidebarNav"] * {display:none !important;}
    
    /* Hide any element with specific text content */
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div:has-text("streamlit app") {display:none !important;}
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div:has-text("climate events") {display:none !important;}
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div:has-text("event study") {display:none !important;}
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div:has-text("live markets") {display:none !important;}
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div:has-text("methodology") {display:none !important;}
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div:has-text("overview") {display:none !important;}
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div:has-text("regional comparison") {display:none !important;}
    
    /* Nuclear option - hide all sidebar content except our custom elements */
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div:not([data-testid="stSidebarUserContent"]) {display:none !important;}
    .stApp > div[data-testid="stSidebar"] > div[data-testid="stSidebarContent"] > div[data-testid="stSidebarUserContent"] {display:block !important;}
</style>
""",
    unsafe_allow_html=True,
)

# JavaScript to remove default navigation elements
st.markdown(
    """
<script>
function removeUnwantedElements() {
    // Remove all sidebar navigation elements
    const sidebarNav = document.querySelector('[data-testid="stSidebarNav"]');
    if (sidebarNav) {
        sidebarNav.remove();
    }
    
    // Remove any elements containing specific text
    const sidebarContent = document.querySelector('[data-testid="stSidebarContent"]');
    if (sidebarContent) {
        const elements = sidebarContent.querySelectorAll('*');
        elements.forEach(el => {
            const text = el.textContent || el.innerText || '';
            if (text.includes('streamlit app') || 
                text.includes('climate events') || 
                text.includes('event study') || 
                text.includes('live markets') || 
                text.includes('methodology') || 
                text.includes('overview') || 
                text.includes('regional comparison')) {
                el.remove();
            }
        });
    }
    
    // Hide any remaining navigation elements
    const navElements = document.querySelectorAll('[data-testid="stSidebarNav"]');
    navElements.forEach(el => el.style.display = 'none');
}

// Run immediately and then every 500ms
removeUnwantedElements();
setInterval(removeUnwantedElements, 500);

// Also run when DOM changes
const observer = new MutationObserver(removeUnwantedElements);
observer.observe(document.body, { childList: true, subtree: true });
</script>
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
