import streamlit as st

# Minimal test app
st.title("🌍 Climate Events Dashboard - Test")
st.write("Testing basic functionality...")

if st.button("Test Button"):
    st.success("✅ Dashboard is working!")

st.info("If you see this without 404 errors in console, the fix worked!")
