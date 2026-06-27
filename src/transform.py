import pandas as pd
from datetime import datetime
import logging


def categorize_temperature(temp: float) -> str:
    """Classify temperature into human-readable categories."""
    if temp >= 45:
        return "extreme_heat"
    elif temp >= 35:
        return "very_hot"
    elif temp >= 25:
        return "hot"
    elif temp >= 15:
        return "warm"
    elif temp >= 5:
        return "mild"
    else:
        return "cold"


def categorize_humidity(humidity: float) -> str:
    """Classify humidity level."""
    if humidity >= 80:
        return "very_humid"
    elif humidity >= 60:
        return "humid"
    elif humidity >= 40:
        return "moderate"
    else:
        return "dry"


def categorize_wind(speed_ms: float) -> str:
    """Classify wind speed using Beaufort scale (simplified)."""
    if speed_ms >= 17:
        return "strong"
    elif speed_ms >= 8:
        return "moderate"
    elif speed_ms >= 3:
        return "light"
    else:
        return "calm"


def transform_weather_data(raw_data: list) -> pd.DataFrame:
    
    records = []

    for item in raw_data:
        try:
            temp     = round(item["main"]["temp"],       2)
            feels    = round(item["main"]["feels_like"], 2)
            wind_spd = item["wind"]["speed"]

            record = {
                # Location
                "city":                  item["name"],
                "country":               item["sys"]["country"],
                # Temperature
                "temperature_c":         temp,
                "feels_like_c":          feels,
                "temp_min_c":            round(item["main"]["temp_min"], 2),
                "temp_max_c":            round(item["main"]["temp_max"], 2),
                "heat_index_diff":       round(feels - temp, 2),  # enriched column
                # Atmosphere
                "humidity_pct":          item["main"]["humidity"],
                "pressure_hpa":          item["main"]["pressure"],
                "visibility_m":          item.get("visibility", None),
                # Wind
                "wind_speed_ms":         wind_spd,
                "wind_direction_deg":    item["wind"].get("deg", None),
                # Sky
                "weather_main":          item["weather"][0]["main"],
                "weather_description":   item["weather"][0]["description"],
                "clouds_pct":            item["clouds"]["all"],
                # Enriched categories
                "temp_category":         categorize_temperature(temp),
                "humidity_category":     categorize_humidity(item["main"]["humidity"]),
                "wind_category":         categorize_wind(wind_spd),
                # Metadata
                "extracted_at":          datetime.utcnow(),
            }
            records.append(record)

        except (KeyError, IndexError) as e:
            logging.warning(f"Skipping malformed record for '{item.get('name', '?')}': {e}")
            continue

    df = pd.DataFrame(records)

    # Summary log
    hottest = df.loc[df["temperature_c"].idxmax()]
    most_humid = df.loc[df["humidity_pct"].idxmax()]

    logging.info(f"Transform complete — {len(df)} cities")
    logging.info(f"  Hottest  : {hottest['city']} ({hottest['temperature_c']}C)")
    logging.info(f"  Humidity : {most_humid['city']} ({most_humid['humidity_pct']}%)")
    logging.info(f"  Avg temp : {df['temperature_c'].mean():.1f}C")

    return df
