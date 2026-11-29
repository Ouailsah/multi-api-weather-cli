import requests
import sys

if len(sys.argv) != 2:
    sys.exit("Usage: python main.py <city>")

try:
    geo_res = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": sys.argv[1], "count": 1, "language": "en", "format": "json"},
        timeout=10,
    )
    geo_res.raise_for_status()
except requests.RequestException as e:
    sys.exit(f"Request failed: {e}")

results = geo_res.json().get("results")
if not results:
    sys.exit("City not found")

name = results[0]["name"]
lat = results[0]["latitude"]
lon = results[0]["longitude"]

try:
    weather_res = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={"latitude": lat, "longitude": lon, "current_weather": True},
        timeout=10,
    )
    weather_res.raise_for_status()
except requests.RequestException as e:
    sys.exit(f"Request failed: {e}")

weather = weather_res.json()["current_weather"]
print(f"{name}: {weather['temperature']}°C, wind {weather['windspeed']} km/h")
