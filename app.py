import streamlit as st
import pandas as pd
import plotly.express as px

from api_service import search_city, get_air_quality
from aqi_engine import get_aqi_status, get_prevention_tips


st.set_page_config(
    page_title="NIVAIRIS | Air Intelligence",
    page_icon="🌍",
    layout="wide"
)

# ---------------- DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background-color: #0B1220;
    color: #F1F5F9;
}
[data-testid="stSidebar"] {
    background-color: #111C2D;
}
h1, h2, h3 {
    color: #F1F5F9;
}
[data-testid="stMetric"] {
    background-color: #162438;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #263A50;
}
.stButton button {
    background-color: #14B8A6;
    color: white;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.title("🌍 NIVAIRIS")
st.subheader("Intelligent Air Quality & Health Intelligence")
st.caption("Monitor air. Understand pollution. Protect health.")

st.divider()


# ---------------- LOCATION SEARCH ----------------

st.sidebar.title("📍 Location Explorer")

city_input = st.sidebar.text_input(
    "Search for a city",
    value="Kolkata",
    placeholder="Enter city name..."
)

selected_city = None

if st.sidebar.button("Search Location", use_container_width=True):
    try:
        matches = search_city(city_input)

        if matches:
            st.session_state["matches"] = matches
            st.session_state["selected_index"] = 0
        else:
            st.sidebar.error("No matching city found.")

    except Exception as e:
        st.sidebar.error(f"Location search failed: {e}")


if "matches" not in st.session_state:
    try:
        st.session_state["matches"] = search_city("Kolkata")
        st.session_state["selected_index"] = 0
    except Exception:
        st.session_state["matches"] = []

matches = st.session_state["matches"]

if matches:

    city_options = [
        f'{m["name"]}, {m["country"]}'
        for m in matches
    ]

    chosen = st.sidebar.selectbox(
        "Choose your location",
        range(len(matches)),
        format_func=lambda i: city_options[i]
    )

    selected_city = matches[chosen]

else:
    st.error("Unable to load city information. Please try again.")
    st.stop()


# ---------------- FETCH DATA ----------------

@st.cache_data(ttl=900)
def load_data(lat, lon):
    return get_air_quality(lat, lon)


try:
    data = load_data(
        selected_city["latitude"],
        selected_city["longitude"]
    )

    current = data["current"]
    hourly = data["hourly"]

except Exception as e:
    st.error(f"Unable to retrieve air-quality data: {e}")
    st.stop()


aqi = current.get("us_aqi")
status, description = get_aqi_status(aqi)

st.caption(
    f'📍 {selected_city["name"]}, '
    f'{selected_city["country"]}'
)

st.caption(
    f'Last model reading: {current.get("time", "Unavailable")}'
)


# ---------------- AQI OVERVIEW ----------------

st.header("Air Quality Overview")

c1, c2, c3 = st.columns(3)

with c1:
    st.metric(
        "Current US AQI",
        aqi if aqi is not None else "N/A"
    )

with c2:
    st.metric(
        "PM2.5",
        f'{current.get("pm2_5", "N/A")} µg/m³'
    )

with c3:
    st.metric(
        "PM10",
        f'{current.get("pm10", "N/A")} µg/m³'
    )

st.markdown(
    f"### Air Quality Status: **{status}**"
)

st.info(description)

st.divider()


# ---------------- POLLUTANTS ----------------

st.header("Pollutant Analysis")

pollutants = {
    "PM2.5": current.get("pm2_5"),
    "PM10": current.get("pm10"),
    "Carbon Monoxide": current.get("carbon_monoxide"),
    "Nitrogen Dioxide": current.get("nitrogen_dioxide"),
    "Sulphur Dioxide": current.get("sulphur_dioxide"),
    "Ozone": current.get("ozone")
}

cols = st.columns(3)

for i, (name, value) in enumerate(pollutants.items()):
    with cols[i % 3]:
        display = (
            f"{value} µg/m³"
            if value is not None else "Unavailable"
        )
        st.metric(name, display)


st.divider()


# ---------------- AQI GRAPH ----------------

st.header("Air Quality Trends")

df = pd.DataFrame({
    "Time": hourly["time"],
    "US AQI": hourly["us_aqi"],
    "PM2.5": hourly["pm2_5"],
    "PM10": hourly["pm10"]
})

df["Time"] = pd.to_datetime(df["Time"])

fig = px.line(
    df,
    x="Time",
    y="US AQI",
    title="Hourly Air Quality Index",
    markers=True,
    template="plotly_dark"
)

fig.update_layout(
    paper_bgcolor="#0B1220",
    plot_bgcolor="#0B1220",
    font_color="white"
)

st.plotly_chart(fig, use_container_width=True)


# ---------------- POLLUTANT GRAPH ----------------

pollutant_df = pd.DataFrame({
    "Pollutant": list(pollutants.keys()),
    "Concentration": [
        value if value is not None else 0
        for value in pollutants.values()
    ]
})

fig2 = px.bar(
    pollutant_df,
    x="Pollutant",
    y="Concentration",
    title="Pollutant Concentration",
    template="plotly_dark"
)

st.plotly_chart(fig2, use_container_width=True)


# ---------------- CITY COMPARISON ----------------

st.divider()
st.header("🌎 Compare Other Cities")

comparison_input = st.text_input(
    "Enter another city to compare",
    placeholder="Example: Delhi"
)

if st.button("Compare City"):

    if comparison_input.strip():

        try:
            locations = search_city(comparison_input)

            if locations:
                city = locations[0]

                comparison_data = get_air_quality(
                    city["latitude"],
                    city["longitude"]
                )

                comparison_aqi = (
                    comparison_data["current"].get("us_aqi")
                )

                comparison_status, _ = get_aqi_status(
                    comparison_aqi
                )

                st.subheader(
                    f'{city["name"]}, {city["country"]}'
                )

                st.metric(
                    "Comparison AQI",
                    comparison_aqi
                    if comparison_aqi is not None else "N/A"
                )

                st.write(
                    f"Air Quality: **{comparison_status}**"
                )

                if aqi is not None and comparison_aqi is not None:
                    if aqi < comparison_aqi:
                        st.success(
                            f'{selected_city["name"]} has a lower AQI.'
                        )
                    elif aqi > comparison_aqi:
                        st.warning(
                            f'{city["name"]} has a lower AQI.'
                        )
                    else:
                        st.info("Both cities have the same AQI.")

            else:
                st.error("City not found.")

        except Exception as e:
            st.error(f"Comparison failed: {e}")


# ---------------- HEALTH ADVISORY ----------------

st.divider()

st.header("🛡️ Health Advisory & Prevention")

tips = get_prevention_tips(aqi)

for tip in tips:
    st.markdown(f"- {tip}")


# ---------------- DATA SOURCE ----------------

st.divider()

st.subheader("About the Data")

st.write("""
Air-quality estimates are retrieved from the Open-Meteo Air Quality API,
which uses atmospheric composition models.

The displayed index is the United States AQI (US AQI).
It is not an official CPCB station reading or India's National AQI.

Readings are model estimates and may differ from nearby monitoring stations.
""")

st.markdown(
    "[Air Quality Data: Open-Meteo](https://open-meteo.com/en/docs/air-quality-api)"
)

st.caption("NIVAIRIS | Intelligent Environmental Monitoring Platform")
