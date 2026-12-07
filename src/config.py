import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = BASE_DIR / "config"
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
LOG_DIR = BASE_DIR / "logs"

def load_json(file_path: Path) -> dict | list:

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)

def load_settings() -> dict:
    return load_json(CONFIG_DIR / "settings.json")

def load_locations() -> list[dict]:
    return load_json(CONFIG_DIR / "locations.json")