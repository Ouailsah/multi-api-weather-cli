# Multi-API Weather CLI

A lightweight Python command-line application that chains two REST APIs to resolve city coordinates and fetch live weather data.

## How It Works
1. **Geocoding API (`geocoding-api.open-meteo.com`):** Converts a user-supplied city name into geographic coordinates (`latitude` and `longitude`).
2. **Forecast API (`api.open-meteo.com`):** Queries real-time temperature and wind speed for the resolved coordinates.
3. **Error Handling:** Gracefully handles missing CLI arguments, network timeouts, HTTP errors, and unknown city names.

## Tech Stack
- **Language:** Python 3.x
- **Libraries:** `requests`, `sys`

## Setup & Usage
1. Clone the repository:
   ```bash
   git clone https://github.com
   cd multi-api-weather-cli
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the CLI with a city name:
   ```bash
   python main.py Algiers
   ```
   **Example Output:**
   ```text
   Algiers: 18.4°C, wind 11.2 km/h
   ```
