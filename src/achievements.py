"""
achievements.py - Achievement definitions, unlock logic, and popup management.
"""

from __future__ import annotations
from typing import List, Callable, Dict
import pygame
from src.particles import AchievementPopup


# ── Achievement definitions ────────────────────────────────────────────────

ACHIEVEMENT_DEFS: List[Dict] = [
    {"id": "first_slice",   "name": "First Blood",       "desc": "Slice your first fruit"},
    {"id": "slice_10",      "name": "Getting Warmed Up",  "desc": "Slice 10 fruits"},
    {"id": "slice_100",     "name": "Fruit Destroyer",    "desc": "Slice 100 fruits"},
    {"id": "slice_500",     "name": "Unstoppable",        "desc": "Slice 500 fruits"},
    {"id": "combo_5",       "name": "Combo King",         "desc": "5x combo"},
    {"id": "combo_10",      "name": "Combo Master",       "desc": "10x combo"},
    {"id": "score_500",     "name": "High Roller",        "desc": "Score 500 points"},
    {"id": "score_1000",    "name": "Thousand Club",      "desc": "Score 1000 points"},
    {"id": "bomb_survivor", "name": "Bomb Survivor",      "desc": "Finish a game with a bomb on screen"},
    {"id": "level_5",       "name": "Veteran",            "desc": "Reach Level 5"},
    {"id": "perfect_life",  "name": "Untouchable",        "desc": "Keep 3 lives to level 3"},
]

_DEF_MAP = {a["id"]: a for a in ACHIEVEMENT_DEFS}


class AchievementManager:
    """Tracks unlocked achievements and manages popup queue."""

    def __init__(self, unlocked: Dict[str, bool],
                 font_small: pygame.font.Font,
                 font_big: pygame.font.Font,
                 on_unlock: Callable[[str], None] | None = None) -> None:
        self._unlocked = unlocked          # persisted dict
        self._font_small = font_small
        self._font_big   = font_big
        self._popups: List[AchievementPopup] = []
        self._on_unlock = on_unlock        # callback to save

    def check(self, achievement_id: str) -> bool:
        """Unlock achievement if not already unlocked. Returns True if newly unlocked."""
        if self._unlocked.get(achievement_id):
            return False
        self._unlocked[achievement_id] = True
        name = _DEF_MAP.get(achievement_id, {}).get("name", achievement_id)
        self._popups.append(
            AchievementPopup(name, self._font_small, self._font_big)
        )
        if self._on_unlock:
            self._on_unlock(achievement_id)
        return True

    def update(self, dt_ms: float) -> None:
        for p in self._popups:
            p.update(dt_ms)
        self._popups = [p for p in self._popups if p.alive]

    def draw(self, surf: pygame.Surface) -> None:
        for i, p in enumerate(self._popups):
            # stack multiple popups
            orig_y = p._y
            p._y = orig_y - i * 90
            p.draw(surf)
            p._y = orig_y

    def is_unlocked(self, achievement_id: str) -> bool:
        return bool(self._unlocked.get(achievement_id))

    @property
    def unlocked(self) -> Dict[str, bool]:
        return self._unlocked
