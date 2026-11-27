def get_aqi_status(aqi):

    if aqi is None:
        return "Unavailable", "No AQI data available"

    if aqi <= 50:
        return "Good", "Air quality is satisfactory."

    elif aqi <= 100:
        return "Moderate", "Acceptable air quality."

    elif aqi <= 150:
        return (
            "Unhealthy for Sensitive Groups",
            "Sensitive individuals should reduce prolonged outdoor activity."
        )

    elif aqi <= 200:
        return (
            "Unhealthy",
            "Everyone may begin experiencing health effects."
        )

    elif aqi <= 300:
        return (
            "Very Unhealthy",
            "Health alert: reduce outdoor exposure."
        )

    else:
        return (
            "Hazardous",
            "Serious health warning. Avoid outdoor exposure."
        )


def get_prevention_tips(aqi):

    if aqi is None:
        return ["Check the air-quality reading again later."]

    if aqi <= 50:
        return [
            "Enjoy normal outdoor activities.",
            "Maintain good ventilation.",
            "Continue regular health precautions."
        ]

    elif aqi <= 100:
        return [
            "Sensitive people should monitor symptoms.",
            "Keep an eye on changing air quality.",
            "Consider reducing prolonged outdoor exertion."
        ]

    elif aqi <= 150:
        return [
            "Children and people with asthma should reduce prolonged outdoor activity.",
            "Consider a well-fitting N95 respirator if exposure is unavoidable.",
            "Keep windows closed when outdoor air is polluted."
        ]

    elif aqi <= 200:
        return [
            "Reduce prolonged outdoor exercise.",
            "Wear a well-fitting N95 respirator outdoors.",
            "Use a suitable indoor air purifier if available.",
            "Avoid areas with heavy traffic and smoke."
        ]

    elif aqi <= 300:
        return [
            "Avoid outdoor physical activities.",
            "Stay indoors with cleaner air.",
            "Use a suitable air purifier.",
            "Wear a well-fitting N95 respirator if going outside is unavoidable."
        ]

    else:
        return [
            "Avoid outdoor exposure as much as possible.",
            "Keep doors and windows closed.",
            "Use a suitable indoor air filtration system.",
            "Follow official local health advisories.",
            "Seek medical attention for serious breathing difficulties."
        ]
