import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from scipy.interpolate import griddata
import folium
from folium.plugins import HeatMap
from streamlit_folium import st_folium

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(layout="wide")

# -----------------------------
# LOAD DATA
# -----------------------------
data = pd.read_excel("data.xlsx")
data["datetime"] = pd.to_datetime(data["datetime"])

latest = data.iloc[-1]

pm25 = latest["pm25"]
pm10 = latest["pm10"]

PM25_LIMIT = 60
PM10_LIMIT = 100

def get_status(value, limit):
    return "Good" if value <= limit else "Unhealthy"

# -----------------------------
# SIDEBAR (Device Panel)
# -----------------------------
st.sidebar.title("AQI System")
st.sidebar.markdown("### Devices")

device_list = ["Sensor A", "Sensor B", "Sensor C"]
selected_device = st.sidebar.radio("Select Device", device_list)

st.sidebar.markdown("---")
st.sidebar.write("Latest PM2.5:", pm25)
st.sidebar.write("Status:", get_status(pm25, PM25_LIMIT))

# -----------------------------
# HEADER
# -----------------------------
st.title("Air Quality Monitoring Dashboard")
st.caption("IoT Based Real-Time Environmental Intelligence")

# -----------------------------
# ROW 1: KPI + Mini Trend + Mini Map
# -----------------------------
col1, col2, col3 = st.columns([1,1,1])

# AQI CARD
with col1:
    st.subheader("AQI")
    st.metric("PM2.5", pm25)
    st.write("Standard:", PM25_LIMIT)
    st.write("Status:", get_status(pm25, PM25_LIMIT))

# MINI TREND
with col2:
    fig_mini = go.Figure()
    fig_mini.add_trace(go.Scatter(
        x=data["datetime"],
        y=data["pm25"],
        mode="lines",
        line=dict(color="green")
    ))
    fig_mini.update_layout(height=250, margin=dict(l=10,r=10,t=10,b=10))
    st.plotly_chart(fig_mini, use_container_width=True)

# MINI MAP
with col3:
    m = folium.Map(location=[data["latitude"].mean(),
                             data["longitude"].mean()],
                   zoom_start=12)
    folium.CircleMarker(
        location=[latest["latitude"], latest["longitude"]],
        radius=8,
        color="green"
    ).add_to(m)
    st_folium(m, height=250, width=350)

st.markdown("---")

# -----------------------------
# ROW 2: POLLUTANTS PANEL
# -----------------------------
st.subheader("Air Pollutants")

col4, col5 = st.columns(2)

with col4:
    st.metric("PM2.5", pm25)
    st.metric("PM10", pm10)

with col5:
    st.metric("PM2.5 Limit", PM25_LIMIT)
    st.metric("PM10 Limit", PM10_LIMIT)

st.markdown("---")

# -----------------------------
# FULL TREND GRAPH
# -----------------------------
st.subheader("Time Series Analysis")

fig = go.Figure()

fig.add_trace(go.Scatter(
    x=data["datetime"],
    y=data["pm25"],
    name="PM2.5"
))

fig.add_trace(go.Scatter(
    x=data["datetime"],
    y=data["pm10"],
    name="PM10"
))

fig.add_hline(y=PM25_LIMIT, line_dash="dash",
              annotation_text="PM2.5 Limit")

fig.add_hline(y=PM10_LIMIT, line_dash="dash",
              annotation_text="PM10 Limit")

fig.update_layout(height=450)

st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# -----------------------------
# SPATIAL HEATMAP
# -----------------------------
st.subheader("Spatial Distribution")

lat = data["latitude"]
lon = data["longitude"]

grid_x, grid_y = np.mgrid[
    lon.min():lon.max():40j,
    lat.min():lat.max():40j
]

grid_z = griddata(
    (lon, lat),
    data["pm25"],
    (grid_x, grid_y),
    method="cubic"
)

m2 = folium.Map(location=[lat.mean(), lon.mean()], zoom_start=11)

heat_data = []

for i in range(grid_x.shape[0]):
    for j in range(grid_x.shape[1]):
        if not np.isnan(grid_z[i][j]):
            heat_data.append([grid_y[i][j],
                              grid_x[i][j],
                              grid_z[i][j]])

HeatMap(heat_data).add_to(m2)

st_folium(m2, height=500, width=1200)
