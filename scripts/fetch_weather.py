"""Fetch real Brno weather data from Open-Meteo archive API."""
import requests
import csv
import sys

URL = "https://archive-api.open-meteo.com/v1/archive"
PARAMS = {
    "latitude": 49.19,
    "longitude": 16.61,
    "start_date": "2021-07-01",
    "end_date": "2022-12-31",
    "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,windspeed_10m_max,weathercode",
    "timezone": "Europe/Prague",
}

OUTPUT = "data/weather_daily.csv"

def main():
    print("Fetching weather data from Open-Meteo...")
    resp = requests.get(URL, params=PARAMS, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    daily = data["daily"]
    dates = daily["time"]
    temp_max = daily["temperature_2m_max"]
    temp_min = daily["temperature_2m_min"]
    precip = daily["precipitation_sum"]
    wind = daily["windspeed_10m_max"]
    wcode = daily["weathercode"]

    rows = zip(dates, temp_max, temp_min, precip, wind, wcode)

    with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "temp_max_c", "temp_min_c", "precipitation_mm", "windspeed_max_kmh", "weathercode"])
        for row in rows:
            writer.writerow(row)

    print(f"Saved {len(dates)} rows to {OUTPUT}")

if __name__ == "__main__":
    main()
