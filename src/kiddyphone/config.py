import json
from dataclasses import dataclass
from functools import cache
from pathlib import Path


@dataclass(frozen=True)
class Config:
    working_dir: Path
    token: str
    chat_id: str | int


@cache
def get_config() -> Config:
    config_path = Path(__file__).resolve().parents[2] / "config.json"
    try:
        with config_path.open(encoding="utf-8") as config_file:
            data = json.load(config_file)
    except FileNotFoundError as exc:
        raise FileNotFoundError(
            f"Missing configuration file: {config_path}. "
            "Copy config.example.json to config.json and fill in its values."
        ) from exc

    if not isinstance(data, dict):
        raise TypeError(f"Configuration in {config_path} must be a JSON object.")

    working_dir = Path(data.get("WORKING_DIR"))
    token = data.get("TOKEN")
    chat_id = data.get("CHAT_ID")

    if not isinstance(working_dir, Path):
        raise TypeError("WORKING_DIR must be a path in config.json.")
    if not isinstance(token, str) or not token:
        raise ValueError("TOKEN must be a non-empty string in config.json.")
    if (
        not isinstance(chat_id, (str, int))
        or isinstance(chat_id, bool)
        or not str(chat_id)
    ):
        raise ValueError(
            "CHAT_ID must be a non-empty string or integer in config.json."
        )

    return Config(working_dir=working_dir, token=token, chat_id=chat_id)
