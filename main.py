import requests
import sys
import time

def get_coordinates(city):
    for attempt in range(3):
        try:
            geo_res = requests.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={"name": city, "count": 1, "language": "en", "format": "json"},
                timeout=10,
            )
            geo_res.raise_for_status()
            break
        except requests.RequestException as e:
            if attempt == 2:
                raise ValueError(f"Geocoding request failed: {e}")
            wait_time = 2 ** attempt
            print(f"Request failed, retrying in {wait_time} seconds...")
            time.sleep(wait_time)
   
    try:
        results = geo_res.json().get("results")
    except ValueError:
        raise ValueError("Geocoding response was not valid JSON") from None
    if not results:
        raise ValueError(f"City '{city}' not found.")
    result = results[0]
    try:
        return result["name"], result["latitude"], result["longitude"]
    except KeyError:
        raise ValueError("Geocoding response is missing required fields") from None

def get_weather(lat, lon):
    for attempt in range(3):
        try:
            weather_res = requests.get(
                "https://api.open-meteo.com/v1/forecast",
                params={"latitude": lat, "longitude": lon, "current_weather": True},
                timeout=10,
            )
            weather_res.raise_for_status()
            break
        except requests.RequestException as e:
            if attempt == 2:
                raise ValueError(f"Weather request failed: {e}")
            wait_time = 2 ** attempt
            print(f"Request failed, retrying in {wait_time} seconds...")
            time.sleep(wait_time)
    try:
        return weather_res.json()["current_weather"]
    except ValueError:
        raise ValueError("Weather response was not valid JSON") from None
    except KeyError:
        raise ValueError("Weather response is missing 'current_weather'") from None

def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python main.py <city>")
    try:
        name , lat, lon = get_coordinates(sys.argv[1])
        weather = get_weather(lat, lon)
    except ValueError as e:
        sys.exit(str(e))
    print(f"{name}: {weather['temperature']}°C, wind {weather['windspeed']} km/h")

if __name__ == "__main__":
    main()