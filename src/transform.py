import json
import logging
from pathlib import Path

import pandas as pd


logger = logging.getLogger(__name__)


def read_raw_data(file_path: Path) -> dict:

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def transform_air_quality(payload: dict) -> pd.DataFrame:

    metadata = payload["metadata"]
    data = payload["data"]

    hourly = data["hourly"]

    df = pd.DataFrame(hourly)

    df = df.rename(columns={
        "time": "valid_time"
    })

    df["valid_time"] = pd.to_datetime(
        df["valid_time"],
        utc=True,
        errors="raise"
    )

    df["location_id"] = metadata["location_id"]

    df["fetched_at"] = pd.to_datetime(
        metadata["fetched_at"],
        utc=True,
        errors="raise"
    )

    df["source"] = metadata["source"]
    df["data_type"] = metadata["data_type"]

    df["model_domain"] = (
        metadata["request_params"]["domains"]
    )

    df["grid_latitude"] = data["latitude"]
    df["grid_longitude"] = data["longitude"]

    logger.info(
        "Transformed %s hourly records for %s",
        len(df),
        metadata["location_id"]
    )

    return df