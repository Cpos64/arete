from __future__ import annotations

import json
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parents[1] / "data" / "config.json"

DEFAULTS = {
    "morning_time": "06:00",
    "evening_time": "18:00",
}


def load_config() -> dict:
    if CONFIG_PATH.exists():
        try:
            data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            return {**DEFAULTS, **data}
        except json.JSONDecodeError:
            return dict(DEFAULTS)
    return dict(DEFAULTS)
