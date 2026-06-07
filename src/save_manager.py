"""
save_manager.py - JSON-based persistence for scores, settings, achievements.
"""

import json, os, logging
from typing import Any

log = logging.getLogger(__name__)


def _load(path: str, default: Any) -> Any:
    """Load JSON from *path*, returning *default* on any error."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError, OSError) as e:
        log.warning("Could not load %s (%s) — using defaults.", path, e)
        return default


def _save(path: str, data: Any) -> None:
    """Write *data* as JSON to *path*, creating parent dirs as needed."""
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except OSError as e:
        log.error("Could not save %s: %s", path, e)


# ── Public API ─────────────────────────────────────────────────────────────

def load_settings(path: str) -> dict:
    defaults = {
        "music_vol": 0.5,
        "sfx_vol":   0.7,
        "fullscreen": False,
        "show_fps":   False,
    }
    data = _load(path, {})
    defaults.update(data)
    return defaults


def save_settings(path: str, settings: dict) -> None:
    _save(path, settings)


def load_highscores(path: str) -> dict:
    defaults = {"high_score": 0, "top_combo": 0, "total_sliced": 0}
    data = _load(path, {})
    defaults.update(data)
    return defaults


def save_highscores(path: str, scores: dict) -> None:
    _save(path, scores)


def load_achievements(path: str) -> dict:
    defaults: dict = {}
    data = _load(path, {})
    defaults.update(data)
    return defaults


def save_achievements(path: str, achievements: dict) -> None:
    _save(path, achievements)
