"""
Weather Tool — Get current weather for any city using Open-Meteo (free, no API key).
"""


async def get_weather(city: str) -> str:
    """Fetch current weather for a city using Open-Meteo geocoding + forecast."""
    import httpx

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            # Step 1: Geocode the city
            geo_url = f"https://geocoding-api.open-meteo.com/v1/search"
            geo_resp = await client.get(geo_url, params={
                "name": city,
                "count": 1,
                "language": "en"
            })
            geo_resp.raise_for_status()
            geo_data = geo_resp.json()

            if not geo_data.get("results"):
                return f"City '{city}' not found. Please check the spelling."

            location = geo_data["results"][0]
            lat = location["latitude"]
            lon = location["longitude"]
            name = location.get("name", city)
            country = location.get("country", "")

            # Step 2: Get weather
            weather_url = "https://api.open-meteo.com/v1/forecast"
            weather_resp = await client.get(weather_url, params={
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
                "timezone": "auto"
            })
            weather_resp.raise_for_status()
            weather_data = weather_resp.json()

            current = weather_data.get("current", {})
            temp = current.get("temperature_2m", "N/A")
            feels_like = current.get("apparent_temperature", "N/A")
            humidity = current.get("relative_humidity_2m", "N/A")
            wind = current.get("wind_speed_10m", "N/A")
            code = current.get("weather_code", 0)

            weather_desc = _get_weather_description(code)

            return (
                f"🌤️ **Weather in {name}, {country}**\n"
                f"- Temperature: **{temp}°C** (feels like {feels_like}°C)\n"
                f"- Condition: {weather_desc}\n"
                f"- Humidity: {humidity}%\n"
                f"- Wind Speed: {wind} km/h"
            )

    except Exception as e:
        return f"Weather data unavailable: {str(e)}"


def _get_weather_description(code: int) -> str:
    """Map WMO weather codes to descriptions."""
    codes = {
        0: "☀️ Clear sky",
        1: "🌤️ Mainly clear", 2: "⛅ Partly cloudy", 3: "☁️ Overcast",
        45: "🌫️ Fog", 48: "🌫️ Rime fog",
        51: "🌧️ Light drizzle", 53: "🌧️ Moderate drizzle", 55: "🌧️ Dense drizzle",
        61: "🌧️ Slight rain", 63: "🌧️ Moderate rain", 65: "🌧️ Heavy rain",
        71: "🌨️ Slight snow", 73: "🌨️ Moderate snow", 75: "🌨️ Heavy snow",
        80: "🌦️ Rain showers", 95: "⛈️ Thunderstorm",
    }
    return codes.get(code, f"Unknown ({code})")
