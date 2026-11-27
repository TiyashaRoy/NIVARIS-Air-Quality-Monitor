import requests

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
AQI_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"


def search_city(city_name):
    params = {
        "name": city_name,
        "count": 5,
        "language": "en",
        "format": "json"
    }

    response = requests.get(GEO_URL, params=params, timeout=20)
    response.raise_for_status()

    results = response.json().get("results", [])

    if not results:
        return []

    return [
        {
            "name": item["name"],
            "country": item.get("country", "Unknown"),
            "latitude": item["latitude"],
            "longitude": item["longitude"],
            "admin": item.get("admin1", "")
        }
        for item in results
    ]


def get_air_quality(latitude, longitude):
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "us_aqi,pm2_5,pm10,carbon_monoxide,"
            "nitrogen_dioxide,sulphur_dioxide,ozone"
        ),
        "hourly": (
            "us_aqi,pm2_5,pm10,nitrogen_dioxide,"
            "sulphur_dioxide,ozone"
        ),
        "past_days": 2,
        "forecast_days": 2,
        "timezone": "auto"
    }

    response = requests.get(AQI_URL, params=params, timeout=30)
    response.raise_for_status()

    return response.json()
