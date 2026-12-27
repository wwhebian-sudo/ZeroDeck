"""Persistent JSON configuration for ZeroDeck."""

import json
import os
from dataclasses import asdict, dataclass, field
from typing import List

_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(_BASE_DIR, "zerodeck_config.json")


@dataclass
class Config:
    theme: str = "teal"
    lang: str = "zh"  # "zh" or "en"
    clock_24h: bool = True
    sound: bool = True
    show_seconds: bool = True
    auto_sleep_min: int = 5
    brightness: int = 85
    favorites: List[str] = field(default_factory=lambda: ["demo_gate.sub", "demo_tv.ir"])

    def save(self, path: str = CONFIG_PATH) -> None:
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(asdict(self), f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    @classmethod
    def load(cls, path: str = CONFIG_PATH) -> "Config":
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                known = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
                return cls(**known)
            except Exception:
                pass
        return cls()
