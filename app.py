%%writefile app.py

import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="NIVAIRIS | Smart Air Quality",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CUSTOM DESIGN ----------------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #071827, #102d40);
    color: #f3f8fc;
}
[data-testid="stSidebar"] {
    background: #0b2233;
}
.main-title {
    font-size: 42px;
    font-weight: 800;
    color: #55e6c1;
    letter-spacing: 2px;
}
.subtitle {
    color: #b6cbd8;
    font-size: 17px;
}
.metric-card {
    background: #16384b;
    padding: 20px;
    border-radius: 16px;
    border: 1px solid #28546a;
}
.section-title {
    color: #55e6c1;
    font-size: 23px;
    font-weight: 700;
}
div.stButton > button {
    background: #36c9a3;
    color: #06251f;
    border-radius: 10px;
    border: none;
    font-weight: 700;
    padding: 10px 22px;
}
div.stButton > button:hover {
    background: #65efd0;
    color: #06251f;
}
</style>
""", unsafe_allow_html=True)

# ---------------- AQI FUNCTIONS ----------------
def get_aqi_category(aqi):
    if aqi <= 50:
        return "Good", "Air quality is satisfactory.", "#22c55e"
    elif aqi <= 100:
        return "Moderate", "Sensitive people should take extra care.", "#eab308"
    elif aqi <= 150:
        return "Unhealthy for Sensitive Groups", "Sensitive groups should reduce prolonged outdoor activity.", "#f97316"
    elif aqi <= 200:
        return "Unhealthy", "Consider limiting outdoor activity.", "#ef4444"
    elif aqi <= 300:
        return "Very Unhealthy", "Avoid prolonged outdoor activity.", "#a855f7"
    return "Hazardous", "Avoid outdoor activity where possible.", "#991b1b"


@st.cache_data(ttl=900)
def get_coordinates(city):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {
        "name": city,
        "count": 1,
        "language": "en",
        "format": "json"
    }
    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    results = response.json().get("results", [])
    return results[0] if results else None


@st.cache_data(ttl=900)
def get_air_quality(latitude, longitude):
    url = "https://air-quality-api.open-meteo.com/v1/air-quality"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "us_aqi,pm2_5,pm10,carbon_monoxide,"
            "nitrogen_dioxide,sulphur_dioxide,ozone"
        ),
        "timezone": "auto"
    }
    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()
    return response.json()


def load_city_data(city):
    location = get_coordinates(city)
    if not location:
        return None, None

    data = get_air_quality(
        location["latitude"],
        location["longitude"]
    )
    return location, data


# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("## 🌍 NIVAIRIS")
    st.caption("Smart Air Quality Intelligence")
    st.divider()

    st.markdown("### Navigation")
    st.write("🏠 Dashboard")
    st.write("📊 Pollution Analytics")
    st.write("🩺 Health Recommendations")
    st.write("🌐 City Comparison")

    st.divider()
    st.markdown("### About this project")
    st.write(
        "NIVAIRIS helps people understand air pollution "
        "through AQI estimates, pollutant analysis and "
        "health guidance."
    )
    st.caption("Data source: Open-Meteo Air Quality API")


# ---------------- HEADER ----------------
st.markdown('<div class="main-title">NIVAIRIS 🌍</div>',
            unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Next-generation Intelligent Air Quality & Risk Intelligence System</div>',
    unsafe_allow_html=True
)

st.write("")
st.markdown(
    "Monitor air quality. Understand pollution. Breathe smarter."
)

# ---------------- CITY SEARCH ----------------
st.markdown("### 🔎 Explore Air Quality")

with st.form("city_search"):
    city = st.text_input(
        "Enter a city",
        placeholder="Example: Kolkata, Delhi, Mumbai..."
    )
    search_button = st.form_submit_button("Check Air Quality")

if "location" not in st.session_state:
    st.session_state.location = None
    st.session_state.air_data = None

if search_button:
    if not city.strip():
        st.warning("Please enter a city name.")
    else:
        try:
            with st.spinner("Analysing air quality..."):
                location, data = load_city_data(city.strip())

            if location is None:
                st.error("City not found. Please try another city.")
                st.session_state.location = None
                st.session_state.air_data = None
            else:
                st.session_state.location = location
                st.session_state.air_data = data
                st.success("Air quality information retrieved!")

        except requests.exceptions.RequestException as error:
            st.error(f"Unable to retrieve data: {error}")

# ---------------- DASHBOARD ----------------
location = st.session_state.location
data = st.session_state.air_data

if location and data:
    current = data.get("current", {})
    aqi = current.get("us_aqi")

    st.divider()
    st.markdown(
        f"### 📍 {location['name']}, {location.get('country', '')}"
    )

    if aqi is None:
        st.warning("AQI information is currently unavailable.")
    else:
        category, advice, category_color = get_aqi_category(aqi)

        # AQI GAUGE
        gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=aqi,
            title={"text": "US Air Quality Index"},
            number={"font": {"size": 42, "color": "white"}},
            gauge={
                "axis": {"range": [0, 300]},
                "bar": {"color": category_color},
                "bgcolor": "#16384b",
                "steps": [
                    {"range": [0, 50], "color": "#14532d"},
                    {"range": [50, 100], "color": "#713f12"},
                    {"range": [100, 150], "color": "#7c2d12"},
                    {"range": [150, 200], "color": "#7f1d1d"},
                    {"range": [200, 300], "color": "#581c87"}
                ]
            }
        ))
        gauge.update_layout(
            height=300,
            paper_bgcolor="#102d40",
            font={"color": "white"},
            margin=dict(l=25, r=25, t=55, b=15)
        )

        left, right = st.columns([1, 1])

        with left:
            st.plotly_chart(gauge, use_container_width=True)

        with right:
            st.markdown("### Current Air Quality")
            st.markdown(
                f"<h2 style='color:{category_color}'>{category}</h2>",
                unsafe_allow_html=True
            )
            st.info(advice)
            st.caption(
                f"Modelled reading time: {current.get('time', 'Not available')}"
            )

    # METRIC CARDS
    st.markdown("### 📊 Key Pollution Indicators")

    pollutants = {
        "PM2.5": current.get("pm2_5"),
        "PM10": current.get("pm10"),
        "Carbon Monoxide": current.get("carbon_monoxide"),
        "Nitrogen Dioxide": current.get("nitrogen_dioxide"),
        "Sulphur Dioxide": current.get("sulphur_dioxide"),
        "Ozone": current.get("ozone")
    }

    metrics = list(pollutants.items())

    for start in range(0, len(metrics), 3):
        cols = st.columns(3)
        for col, (name, value) in zip(cols, metrics[start:start+3]):
            with col:
                display_value = (
                    f"{value:.2f} µg/m³"
                    if value is not None else "Unavailable"
                )
                st.metric(name, display_value)

    st.divider()

    # INTERACTIVE TABS
    overview_tab, pollution_tab, health_tab = st.tabs([
        "📈 Overview",
        "🧪 Pollutant Analytics",
        "🩺 Health Guidance"
    ])

    with overview_tab:
        st.markdown("### Air Pollution Overview")
        available = {
            name: value
            for name, value in pollutants.items()
            if value is not None
        }

        if available:
            df = pd.DataFrame(
                list(available.items()),
                columns=["Pollutant", "Concentration (µg/m³)"]
            )

            fig = px.bar(
                df,
                x="Pollutant",
                y="Concentration (µg/m³)",
                color="Pollutant",
                title="Pollutant Concentration Overview",
                template="plotly_dark"
            )
            fig.update_layout(
                paper_bgcolor="#102d40",
                plot_bgcolor="#16384b"
            )
            st.plotly_chart(fig, use_container_width=True)

    with pollution_tab:
        st.markdown("### Explore Individual Pollutants")

        available_names = [
            name for name, value in pollutants.items()
            if value is not None
        ]

        if available_names:
            selected = st.selectbox(
                "Choose a pollutant",
                available_names
            )
            selected_value = pollutants[selected]

            st.metric(
                f"{selected} concentration",
                f"{selected_value:.2f} µg/m³"
            )

            st.write(
                "Pollutant concentrations are shown in the units "
                "returned by the data provider."
            )

            st.caption(
                "Concentration alone does not determine health risk; "
                "exposure duration and pollutant-specific standards matter."
            )

    with health_tab:
        st.markdown("### 🩺 Health & Prevention Guidance")

        if aqi is not None:
            category, advice, category_color = get_aqi_category(aqi)

            st.markdown(f"**Air quality status:** {category}")
            st.write(advice)

            if aqi <= 50:
                tips = [
                    "Enjoy normal outdoor activities.",
                    "Continue regular healthy habits.",
                    "Keep checking local air-quality updates."
                ]
            elif aqi <= 100:
                tips = [
                    "Sensitive individuals should monitor symptoms.",
                    "Consider reducing prolonged outdoor exertion if affected.",
                    "Keep windows closed if outdoor air worsens."
                ]
            elif aqi <= 150:
                tips = [
                    "Children and sensitive individuals should limit strenuous outdoor activity.",
                    "Consider moving exercise indoors.",
                    "Follow local public-health advice."
                ]
            elif aqi <= 200:
                tips = [
                    "Reduce prolonged outdoor exertion.",
                    "Sensitive groups should avoid outdoor activity.",
                    "Consider a well-fitting particulate respirator if outdoor exposure is unavoidable."
                ]
            else:
                tips = [
                    "Avoid outdoor physical activity where possible.",
                    "Stay in a cleaner indoor environment.",
                    "Follow local health and emergency guidance."
                ]

            for tip in tips:
                st.write("✓ " + tip)

    st.caption(
        "Data source: Open-Meteo. US AQI and pollutant values are "
        "model-based estimates, not direct CPCB station readings. "
        "Health guidance is general information."
    )

else:
    st.info(
        "👆 Search for a city above to explore its air-quality dashboard."
    )

# ---------------- CITY COMPARISON ----------------
st.divider()
with st.expander("🌐 Compare Two Cities"):
    st.write("Compare the estimated US AQI of two cities.")

    col1, col2 = st.columns(2)
    with col1:
        city_one = st.text_input("First city", "Kolkata")
    with col2:
        city_two = st.text_input("Second city", "Delhi")

    if st.button("Compare Cities"):
        try:
            comparison = []

            with st.spinner("Comparing cities..."):
                for city_name in [city_one, city_two]:
                    loc, city_data = load_city_data(city_name)

                    if loc is None:
                        st.warning(f"Could not find {city_name}.")
                        continue

                    city_aqi = city_data.get("current", {}).get("us_aqi")

                    if city_aqi is not None:
                        comparison.append({
                            "City": loc["name"],
                            "US AQI": city_aqi
                        })

            if comparison:
                compare_df = pd.DataFrame(comparison)
                st.dataframe(compare_df, use_container_width=True)

                compare_fig = px.bar(
                    compare_df,
                    x="City",
                    y="US AQI",
                    color="City",
                    title="City AQI Comparison",
                    template="plotly_dark"
                )
                compare_fig.update_layout(
                    paper_bgcolor="#102d40",
                    plot_bgcolor="#16384b"
                )
                st.plotly_chart(compare_fig, use_container_width=True)

        except requests.exceptions.RequestException as error:
            st.error(f"Comparison failed: {error}")

# ---------------- FOOTER ----------------
st.divider()
st.markdown(
    "<center style='color:#9bb7c7'>"
    "NIVAIRIS © 2026 | Built with Python, Streamlit & Open-Meteo"
    "</center>",
    unsafe_allow_html=True
)
