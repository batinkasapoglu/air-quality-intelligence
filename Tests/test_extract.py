import json
from datetime import datetime
from unittest.mock import Mock

import pytest
import requests

from src.extract import (
    build_params,
    fetch_air_quality,
    save_raw_data
)


@pytest.fixture
def location():

    return {
        "id": "aliaga",
        "name": "Aliaga",
        "latitude": 38.79975,
        "longitude": 26.97203,
        "model_domain": "cams_europe",
        "is_active": True
    }


@pytest.fixture
def settings():

    return {
        "api_url": "https://air-quality-api.open-meteo.com/v1/air-quality",
        "timeout": 30,
        "forecast_days": 3,
        "past_days": 30,
        "api_timezone": "GMT",
        "hourly_variables": [
            "pm2_5",
            "pm10"
        ]
    }


@pytest.fixture
def sample_payload():

    return {
        "metadata": {
            "source": "open-meteo",
            "data_type": "model_output",
            "location_id": "aliaga",
            "fetched_at": "2026-12-05T11:00:00+00:00"
        },
        "data": {
            "hourly": {
                "time": [
                    "2026-12-05T00:00",
                    "2026-12-05T01:00"
                ],
                "pm2_5": [12.5, 15.2],
                "pm10": [18.4, 21.7]
            }
        }
    }

def test_build_params(location, settings):

    params = build_params(location, settings)

    assert params == {
        "latitude": 38.79975,
        "longitude": 26.97203,
        "hourly": "pm2_5,pm10",
        "domains": "cams_europe",
        "timezone": "GMT",
        "forecast_days": 3,
        "past_days": 30
    }

def test_fetch_air_quality(
    monkeypatch,
    location,
    settings,
    sample_payload
):

    mock_response = Mock()

    mock_response.status_code = 200
    mock_response.url = settings["api_url"]

    mock_response.json.return_value = sample_payload["data"]

    mock_get = Mock(return_value=mock_response)

    monkeypatch.setattr(
        "src.extract.requests.get",
        mock_get
    )

    result = fetch_air_quality(location, settings)

    mock_get.assert_called_once_with(
        settings["api_url"],
        params=build_params(location, settings),
        timeout=30
    )

    mock_response.raise_for_status.assert_called_once()
    mock_response.json.assert_called_once()

    assert result["metadata"]["source"] == "open-meteo"
    assert result["metadata"]["location_id"] == "aliaga"
    assert result["metadata"]["data_type"] == "model_output"
    assert result["metadata"]["http_status"] == 200

    fetched_at = datetime.fromisoformat(
        result["metadata"]["fetched_at"]
    )

    assert fetched_at.utcoffset().total_seconds() == 0

    assert result["data"] == sample_payload["data"]


def test_fetch_http_error(
    monkeypatch,
    location,
    settings
):

    mock_response = Mock()

    mock_response.raise_for_status.side_effect = (
        requests.exceptions.HTTPError("400 Bad Request")
    )

    mock_get = Mock(return_value=mock_response)

    monkeypatch.setattr(
        "src.extract.requests.get",
        mock_get
    )

    with pytest.raises(requests.exceptions.HTTPError):

        fetch_air_quality(location, settings)

    mock_response.json.assert_not_called()

def test_save_raw_data(
    monkeypatch,
    tmp_path,
    sample_payload
):

    monkeypatch.setattr(
        "src.extract.RAW_DIR",
        tmp_path
    )

    file_path = save_raw_data(sample_payload)

    assert file_path.exists()

    assert file_path.suffix == ".json"

    assert file_path.parent == (
        tmp_path / "aliaga" / "2026" / "12" / "05"
    )

    with file_path.open("r", encoding="utf-8") as file:

        saved_data = json.load(file)

    assert saved_data == sample_payload

    assert not list(tmp_path.rglob("*.tmp"))

def test_raw_files_are_unique(
    monkeypatch,
    tmp_path,
    sample_payload
):

    monkeypatch.setattr(
        "src.extract.RAW_DIR",
        tmp_path
    )

    first_path = save_raw_data(sample_payload)

    second_path = save_raw_data(sample_payload)

    assert first_path != second_path

    assert first_path.exists()
    assert second_path.exists()

def test_raw_files_are_unique(
    monkeypatch,
    tmp_path,
    sample_payload
):

    monkeypatch.setattr(
        "src.extract.RAW_DIR",
        tmp_path
    )

    first_path = save_raw_data(sample_payload)

    second_path = save_raw_data(sample_payload)

    assert first_path != second_path

    assert first_path.exists()
    assert second_path.exists()