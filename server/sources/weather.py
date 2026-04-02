"""Météo via Open-Meteo API (gratuit, sans clé)."""

from dataclasses import dataclass

import httpx

from server.config import WEATHER_LAT, WEATHER_LON

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

# WMO Weather interpretation codes → (label, icône simplifiée)
WMO_CODES = {
    0: ("Ciel dégagé", "☀"),
    1: ("Plutôt dégagé", "🌤"),
    2: ("Partiellement nuageux", "⛅"),
    3: ("Couvert", "☁"),
    45: ("Brouillard", "🌫"),
    48: ("Brouillard givrant", "🌫"),
    51: ("Bruine légère", "🌦"),
    53: ("Bruine", "🌦"),
    55: ("Bruine forte", "🌧"),
    61: ("Pluie légère", "🌦"),
    63: ("Pluie", "🌧"),
    65: ("Pluie forte", "🌧"),
    71: ("Neige légère", "❄"),
    73: ("Neige", "❄"),
    75: ("Neige forte", "❄"),
    80: ("Averses légères", "🌦"),
    81: ("Averses", "🌧"),
    82: ("Averses fortes", "🌧"),
    95: ("Orage", "⛈"),
    96: ("Orage grêle", "⛈"),
    99: ("Orage forte grêle", "⛈"),
}


@dataclass
class Weather:
    temperature: float
    temp_min: float
    temp_max: float
    condition: str
    icon: str
    sunrise: str  # HH:MM
    sunset: str   # HH:MM


async def fetch_weather() -> Weather:
    params = {
        "latitude": WEATHER_LAT,
        "longitude": WEATHER_LON,
        "current": "temperature_2m,weather_code",
        "daily": "temperature_2m_max,temperature_2m_min,sunrise,sunset",
        "timezone": "Europe/Paris",
        "forecast_days": 1,
    }
    async with httpx.AsyncClient() as client:
        resp = await client.get(OPEN_METEO_URL, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

    current = data["current"]
    daily = data["daily"]
    code = current["weather_code"]
    condition, icon = WMO_CODES.get(code, ("Inconnu", "?"))

    return Weather(
        temperature=current["temperature_2m"],
        temp_min=daily["temperature_2m_min"][0],
        temp_max=daily["temperature_2m_max"][0],
        condition=condition,
        icon=icon,
        sunrise=daily["sunrise"][0][11:16],  # "2024-01-01T08:30" → "08:30"
        sunset=daily["sunset"][0][11:16],
    )
