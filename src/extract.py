import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import requests

from src.config import RAW_DIR


logger = logging.getLogger(__name__)


def build_params(location: dict, settings: dict) -> dict:

    return {
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "hourly": ",".join(settings["hourly_variables"]),
        "domains": location["model_domain"],
        "timezone": settings["api_timezone"],
        "forecast_days": settings["forecast_days"],
        "past_days": settings["past_days"]
    }


def fetch_air_quality(
    location: dict,
    settings: dict
) -> dict:

    params = build_params(location, settings)

    response = requests.get(
        settings["api_url"],
        params=params,
        timeout=settings["timeout"]
    )

    fetched_at = datetime.now(timezone.utc)

    response.raise_for_status()

    data = response.json()

    return {
        "metadata": {
            "source": "open-meteo",
            "data_type": "model_output",
            "location_id": location["id"],
            "fetched_at": fetched_at.isoformat(),
            "request_url": response.url,
            "request_params": params,
            "http_status": response.status_code
        },
        "data": data
    }


def save_raw_data(payload: dict) -> Path:

    metadata = payload["metadata"]

    location_id = metadata["location_id"]

    fetched_at = datetime.fromisoformat(
        metadata["fetched_at"]
    )

    target_dir = (
        RAW_DIR
        / location_id
        / fetched_at.strftime("%Y")
        / fetched_at.strftime("%m")
        / fetched_at.strftime("%d")
    )

    target_dir.mkdir(parents=True, exist_ok=True)

    filename = (
        fetched_at.strftime("%Y%m%dT%H%M%S%fZ")
        + "_"
        + uuid4().hex
        + ".json"
    )

    file_path = target_dir / filename
    temp_path = file_path.with_suffix(".tmp")

    try:

        with temp_path.open("x", encoding="utf-8") as file:

            json.dump(
                payload,
                file,
                ensure_ascii=False,
                indent=2,
                allow_nan=False
            )

        temp_path.replace(file_path)

    except Exception:

        temp_path.unlink(missing_ok=True)

        raise

    return file_path