# app/agent/tools.py

import os
from datetime import datetime
from collections import defaultdict

import requests
from dotenv import load_dotenv

from collections import Counter

load_dotenv()

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
OPENWEATHER_BASE_URL = "https://api.openweathermap.org/data/2.5/forecast"
MAX_FORECAST_DAYS = 5


def get_weather_forecast(destination: str, days: int) -> dict:
    # 1. Validate inputs
    if not destination:
        raise ValueError("Destination cannot be empty")
    if days < 1:
        raise ValueError("Days must be >= 1")
    
    # 2. Call API
    response = requests.get(
        OPENWEATHER_BASE_URL,
        params={
            "q": destination,
            "appid": OPENWEATHER_API_KEY,
            "units": "metric",
        },
        timeout=10,
    )
    
    # 3. Handle errors
    if response.status_code == 404:
        raise ValueError(f"City not found: {destination}")
    if response.status_code != 200:
        raise ValueError(f"OpenWeather API error: {response.status_code} {response.text}")
    
    if days > MAX_FORECAST_DAYS:
        raise ValueError(f"Free tier supports max {MAX_FORECAST_DAYS} days, got {days}")
    
    data = response.json()
    
    if "list" not in data:
        raise ValueError(f"OpenWeather response missing 'list' field: {data}")    

    
    # 4. Aggregate per-day
    data_by_date = defaultdict(list)
    for entry in data.get("list", []):
        dt = datetime.fromtimestamp(entry["dt"])
        date_str = dt.date().isoformat()

        data_by_date[date_str].append(entry)

    # Compute per-day aggregates
    forecast_dict = {}
    for date_str, entries in data_by_date.items():
        temps = [entry["main"]["temp"] for entry in entries]
        avg_temp = sum(temps) / len(temps)
        conditions = [entry["weather"][0]["main"] for entry in entries]
        dominant_condition = Counter(conditions).most_common(1)[0][0]
        forecast_dict[date_str] = {
            "avg_temp_c": round(avg_temp, 1),
            "condition": dominant_condition,
            "rain_mm": sum(entry.get("rain", {}).get("3h", 0) for entry in entries),
        }

    return {
        "destination": destination,
        "forecast": forecast_dict,
    }