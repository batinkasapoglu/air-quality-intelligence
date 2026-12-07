import logging

import requests

from src.transform import transform_air_quality

from src.config import load_settings, load_locations
from src.logger import setup_logging
from src.extract import fetch_air_quality, save_raw_data


logger = logging.getLogger(__name__)


def main() -> int:

    setup_logging()

    settings = load_settings()
    locations = load_locations()

    success_count = 0
    failure_count = 0

    logger.info("Pipeline started")

    for location in locations:

        if not location["is_active"]:
            continue

        location_name = location["name"]

        logger.info(
            "Fetching data for %s",
            location_name
        )

        try:

            payload = fetch_air_quality(
                location,
                settings
            )

            raw_path = save_raw_data(payload)

            df = transform_air_quality(payload)

            logger.info(
            "%s | DataFrame shape: %s",
            location_name,
            df.shape
    )

            print(df.head())
            print(df.dtypes)

            record_count = len(
                payload["data"]["hourly"]["time"]
            )

            logger.info(
                "%s | Received %s hourly records",
                location_name,
                record_count
            )

            logger.info(
                "%s | Raw data saved: %s",
                location_name,
                raw_path
            )

            success_count += 1

        except (
            requests.exceptions.RequestException,
            KeyError,
            TypeError,
            ValueError,
            OSError
        ):

            logger.exception(
                "%s | Extraction failed",
                location_name
            )

            failure_count += 1

    logger.info(
        "Pipeline finished | Success: %s | Failed: %s",
        success_count,
        failure_count
    )

    return 1 if failure_count > 0 else 0


if __name__ == "__main__":

    raise SystemExit(main())