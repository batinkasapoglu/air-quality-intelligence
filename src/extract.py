import json
from pathlib import Path

import requests

BASE_DIR = Path(__file__).resolve().parent.parent

CONFIG_DIR = BASE_DIR / "config"

with open(CONFIG_DIR / "settings.json", encoding="utf-8") as file:
    settings = json.load(file)

with open(CONFIG_DIR / "locations.json", encoding="utf-8") as file:
    locations = json.load(file)

for location in locations:
    if not location["is_active"]:
        continue

    params = {
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "hourly": ",".join(settings["hourly_variables"]),
        "domains": location["model_domain"],
        "timezone": settings["api_timezone"],
        "forecast_days": settings["forecast_days"],
        "past_days": settings["past_days"]
    }

    response = requests.get(settings["api_url"], params=params, timeout=settings["timeout"])

    data = response.json()

    print("Location:", location["name"])
    print("Status code:", response.status_code)
    print("Records:", len(data["hourly"]["time"]))
    print("Variables:", list(data["hourly"].keys()))
    print("Start:", data["hourly"]["time"][0])
    print("End:", data["hourly"]["time"][-1])