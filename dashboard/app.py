import streamlit as st
import pandas as pd
import requests
import time
import plotly.express as px
import os

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="GhostSignal AI", layout="wide", page_icon="👻")

st.title("👻 GhostSignal AI Dashboard")
st.markdown("Predictive Stadium Crowd Management System (Prototype)")

# Refresh rate
st.sidebar.header("Settings")
refresh_rate = st.sidebar.slider("Refresh Rate (seconds)", 1, 10, 2)

placeholder = st.empty()

try:
    response = requests.get(f"{API_URL}/zones")
    if response.status_code == 200:
        zones_data = response.json()
        df = pd.DataFrame(zones_data)
        
        if df.empty:
            st.warning("No data available from backend.")
        else:
            # Top metrics
            col1, col2, col3 = st.columns(3)
            total_density = df['density_count'].sum()
            avg_hr = df['avg_heart_rate'].mean()
            critical_zones = len(df[df['status'] == 'CRITICAL'])
            
            col1.metric("Total Stadium Density", f"{total_density} pax")
            col2.metric("Avg Stadium Heart Rate", f"{avg_hr:.1f} bpm")
            col3.metric("Critical Zones", critical_zones, delta_color="inverse")
            
            # Split layout
            left_col, right_col = st.columns([2, 1])
            
            with left_col:
                st.subheader("Zone Heatmap")
                # Map risk scores to colors
                color_discrete_map = {
                    "NORMAL": "green",
                    "WARNING": "orange",
                    "CRITICAL": "red"
                }
                
                fig = px.bar(
                    df, 
                    x="zone_id", 
                    y="density_count", 
                    color="status",
                    color_discrete_map=color_discrete_map,
                    title="Live Zone Density & Risk Status",
                    hover_data=["avg_heart_rate", "risk_score"]
                )
                st.plotly_chart(fig, use_container_width=True)
                
            with right_col:
                st.subheader("AI Recommendations")
                for _, row in df.iterrows():
                    if row['status'] != 'NORMAL':
                        with st.expander(f"Alert: {row['zone_id']} ({row['status']})", expanded=True):
                            st.write(f"**Risk Score:** {row['risk_score']:.2f}")
                            st.write(f"**Avg HR:** {row['avg_heart_rate']} bpm")
                            st.write(f"**Density:** {row['density_count']}")
                            st.markdown("### Actions:")
                            for rec in row['recommendations']:
                                st.write(f"- {rec}")
            
            st.subheader("Real-time Zone Status (Firestore Mock)")
            st.dataframe(df, use_container_width=True)
            
    else:
        st.error(f"Failed to fetch data from API. Status code: {response.status_code}")
        
except requests.exceptions.ConnectionError:
    st.error(f"Cannot connect to Backend API at {API_URL}. Is it running?")

# Wait and rerun
time.sleep(refresh_rate)
st.rerun()
