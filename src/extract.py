import requests
import os
import logging
from typing import List, Dict

# 10 Gulf + North Africa cities
GULF_CITIES = [
    {"name": "Riyadh",       "country": "SA"},
    {"name": "Jeddah",       "country": "SA"},
    {"name": "Dubai",        "country": "AE"},
    {"name": "Abu Dhabi",    "country": "AE"},
    {"name": "Kuwait City",  "country": "KW"},
    {"name": "Doha",         "country": "QA"},
    {"name": "Manama",       "country": "BH"},
    {"name": "Muscat",       "country": "OM"},
    {"name": "Khartoum",     "country": "SD"},
    {"name": "Cairo",        "country": "EG"},
]


def extract_weather_data(cities: List[Dict] = None) -> List[Dict]:
    
    if cities is None:
        cities = GULF_CITIES

    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        raise ValueError(
            "OPENWEATHER_API_KEY not found in environment variables. "
            "Add it to your .env file."
        )

    results = []
    failed = []

    for city in cities:
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {
            "q": f"{city['name']},{city['country']}",
            "appid": api_key,
            "units": "metric",   # Celsius directly — no Kelvin conversion needed
        }

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            results.append(data)
            logging.info(
                f"  {city['name']:15s} -> {data['main']['temp']:5.1f}C  "
                f"humidity: {data['main']['humidity']}%  "
                f"sky: {data['weather'][0]['description']}"
            )

        except requests.exceptions.HTTPError as e:
            logging.error(f"HTTP error for {city['name']}: {e}")
            failed.append(city["name"])
        except requests.exceptions.Timeout:
            logging.error(f"Timeout for {city['name']}")
            failed.append(city["name"])
        except Exception as e:
            logging.error(f"Unexpected error for {city['name']}: {e}")
            failed.append(city["name"])

    if failed:
        logging.warning(f"Failed cities: {failed}")

    logging.info(
        f"Extraction complete — {len(results)}/{len(cities)} cities successful"
    )
    return results
