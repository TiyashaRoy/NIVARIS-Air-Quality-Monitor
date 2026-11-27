import streamlit as st
import requests
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="NIVAIRIS | Air Quality",
    page_icon="🌍",
    layout="wide"
)

st.title("🌍 NIVAIRIS")
st.subheader("Smart Air Quality Monitoring System")
st.write("Monitor pollution levels and understand the quality of the air around you.")

# AQI categories (US AQI scale)
def get_aqi_category(aqi):
    if aqi <= 50:
        return "Good", "Air quality is satisfactory."
    elif aqi <= 100:
        return "Moderate", "Sensitive people should take care."
    elif aqi <= 150:
        return "Unhealthy for Sensitive Groups", "Sensitive groups should reduce prolonged outdoor activity."
    elif aqi <= 200:
        return "Unhealthy", "Consider limiting outdoor activity."
    elif aqi <= 300:
        return "Very Unhealthy", "Avoid prolonged outdoor activity."
    else:
        return "Hazardous", "Avoid outdoor activity where possible."

# Search for city coordinates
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

    if not results:
        return None

    return results[0]

# Fetch air quality
def get_air_quality(latitude, longitude):
    url = "https://air-quality-api.open-meteo.com/v1/air-quality"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "us_aqi,pm2_5,pm10,carbon_monoxide,nitrogen_dioxide,sulphur_dioxide,ozone",
        "timezone": "auto"
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()
    return response.json()

# City search
city = st.text_input("Enter a city name", "Kolkata")

if st.button("Check Air Quality"):
    if not city.strip():
        st.warning("Please enter a city name.")
    else:
        try:
            with st.spinner("Fetching air quality data..."):
                location = get_coordinates(city)

                if location is None:
                    st.error("City not found. Please try another city.")
                else:
                    data = get_air_quality(
                        location["latitude"],
                        location["longitude"]
                    )

                    current = data.get("current", {})
                    aqi = current.get("us_aqi")

                    st.success(
                        f"Showing results for {location['name']}, "
                        f"{location.get('country', '')}"
                    )

                    if aqi is None:
                        st.warning("AQI data is currently unavailable.")
                    else:
                        category, advice = get_aqi_category(aqi)

                        st.subheader("Current Air Quality")
                        st.metric("US AQI", aqi)
                        st.write(f"**Category:** {category}")
                        st.info(advice)

                    st.divider()
                    st.subheader("Pollutant Analysis")

                    pollutants = {
                        "PM2.5": current.get("pm2_5"),
                        "PM10": current.get("pm10"),
                        "Carbon Monoxide": current.get("carbon_monoxide"),
                        "Nitrogen Dioxide": current.get("nitrogen_dioxide"),
                        "Sulphur Dioxide": current.get("sulphur_dioxide"),
                        "Ozone": current.get("ozone")
                    }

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

                        st.dataframe(df, use_container_width=True)

                        fig = px.bar(
                            df,
                            x="Pollutant",
                            y="Concentration (µg/m³)",
                            title="Pollutant Concentration"
                        )

                        st.plotly_chart(fig, use_container_width=True)

                    st.caption(
                        "Source: Open-Meteo Air Quality API. "
                        "Values are model-based estimates, not direct "
                        "CPCB monitoring-station measurements."
                    )

        except requests.exceptions.RequestException as error:
            st.error(f"Could not connect to the air-quality service: {error}")
        except (KeyError, ValueError) as error:
            st.error(f"Could not process the returned data: {error}")

st.divider()
st.subheader("About NIVAIRIS")
st.write(
    "NIVAIRIS helps users understand air pollution through "
    "AQI readings, pollutant analysis and health guidance."
)
