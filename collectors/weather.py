# collectors/weather.py: Phase 4

import httpx
import time

_cache = {"data": None, "fetched_at": 0}

WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snowfall",
    73: "Moderate snowfall",
    75: "Heavy snowfall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    97: "Heavy thunderstorm",
    99: "Thunderstorm with heavy hail",
}


def build_params(params):
    weather_params = {
        "latitude": params["latitude"],
        "longitude": params["longitude"],
        "temperature_unit": params["temperature_unit"],
        "wind_speed_unit": params["wind_speed_unit"],
        "forecast_days": params["forecast_days"],
        "current": "temperature_2m,weather_code,wind_speed_10m",
        "daily": "temperature_2m_max,temperature_2m_min,weather_code",
        "timezone": "auto",
    }

    return weather_params


def check_weather(config: dict):
    age_seconds = time.time() - _cache["fetched_at"]
    max_age = config["cache_minutes"] * 60

    if _cache["data"] is not None and age_seconds < max_age:
        return _cache["data"]

    url = "https://api.open-meteo.com/v1/forecast"

    params = build_params(config)

    web_reply = httpx.get(url, params=params, timeout=10)

    data = web_reply.json()
    days = []
    for date, high, low, code in zip(
        data["daily"]["time"],
        data["daily"]["temperature_2m_max"],
        data["daily"]["temperature_2m_min"],
        data["daily"]["weather_code"],
    ):
        days.append(
            {
                "date": date,
                "high": high,
                "low": low,
                "weather_code": code,
                "label": WEATHER_CODES.get(code, "unknown"),
            }
        )

    current = {
        "temp": data["current"]["temperature_2m"],
        "wind": data["current"]["wind_speed_10m"],
        "weather_code": data["current"]["weather_code"],
        "label": WEATHER_CODES.get(data["current"]["weather_code"], "unknown"),
    }
    result = {"current": current, "forecast": days}
    _cache["data"] = result
    _cache["fetched_at"] = time.time()

    return result


# TODO
#   CACHE = {data: None, fetched_at: None}
#
#   function get_weather(settings):
#       if cache has data and it is younger than cache_minutes: return it
#       try:
#           GET https://api.open-meteo.com/v1/forecast with lat, lon, current=..., daily=..., timezone=auto
#           reshape: current conditions + zip the daily lists into one object per day
#           add a label/icon for each weather_code (WMO table)
#           store in cache with fetched_at = now
#       except network/API error:
#           log it, return the stale cached data (or an "unavailable" marker)
#       return cached data
