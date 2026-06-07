"""
ui.py - In-game HUD: score, lives, combo counter, level indicator, FPS.
"""

from __future__ import annotations
import math
import pygame
from settings import (
    SCREEN_W, SCREEN_H, MAX_LIVES,
    COL_UI_TEXT, COL_HEART_FULL, COL_HEART_EMPTY,
    COL_SCORE, COL_COMBO, COL_LEVEL,
)


def _draw_heart(surf: pygame.Surface, cx: int, cy: int, r: int,
                filled: bool) -> None:
    col = COL_HEART_FULL if filled else COL_HEART_EMPTY
    # Two overlapping circles + triangle
    pygame.draw.circle(surf, col, (cx - r//2, cy - r//4), r//2)
    pygame.draw.circle(surf, col, (cx + r//2, cy - r//4), r//2)
    pts = [(cx - r, cy - r//4 + 2), (cx + r, cy - r//4 + 2), (cx, cy + r)]
    pygame.draw.polygon(surf, col, pts)


class HUD:
    """Heads-up display drawn over the gameplay scene."""

    def __init__(self, fonts: dict) -> None:
        self._f_score  = fonts.get("score")
        self._f_combo  = fonts.get("combo")
        self._f_small  = fonts.get("small")
        self._f_level  = fonts.get("level")

        # animated combo scale
        self._combo_scale = 1.0
        self._combo_target = 1.0

        # level-up flash
        self._level_flash_alpha = 0
        self._level_flash_text  = ""

    def trigger_combo_bump(self) -> None:
        self._combo_scale = 1.6

    def trigger_level_up(self, level: int) -> None:
        self._level_flash_alpha = 255
        self._level_flash_text  = f"LEVEL {level}!"

    def update(self) -> None:
        # ease combo scale back to 1
        self._combo_scale += (1.0 - self._combo_scale) * 0.18
        # fade level flash
        if self._level_flash_alpha > 0:
            self._level_flash_alpha = max(0, self._level_flash_alpha - 4)

    def draw(self, surf: pygame.Surface, score: int, high_score: int,
             lives: int, combo: int, level: int, fps: int,
             show_fps: bool) -> None:
        # ── Score (top-left) ──────────────────────────────────────────────
        if self._f_score:
            s = self._f_score.render(f"{score:,}", True, COL_SCORE)
            surf.blit(s, (20, 12))
            hs = self._f_small.render(f"BEST {high_score:,}", True, (180, 160, 80))
            surf.blit(hs, (24, 12 + s.get_height()))

        # ── Level (top-centre) ────────────────────────────────────────────
        if self._f_level:
            lv = self._f_level.render(f"LVL {level}", True, COL_LEVEL)
            surf.blit(lv, (SCREEN_W//2 - lv.get_width()//2, 14))

        # ── Lives (top-right) ─────────────────────────────────────────────
        heart_r = 18
        for i in range(MAX_LIVES):
            cx = SCREEN_W - 30 - i * (heart_r * 2 + 10)
            _draw_heart(surf, cx, 32, heart_r, i < lives)

        # ── Combo ──────────────────────────────────────────────────────────
        if combo >= 2 and self._f_combo:
            text = f"×{combo} COMBO!"
            base = self._f_combo.render(text, True, COL_COMBO)
            sc = self._combo_scale
            w = int(base.get_width() * sc)
            h = int(base.get_height() * sc)
            if w > 0 and h > 0:
                scaled = pygame.transform.smoothscale(base, (w, h))
                scaled.set_alpha(220)
                surf.blit(scaled, (SCREEN_W//2 - w//2, SCREEN_H - 120))

        # ── Level-up flash ────────────────────────────────────────────────
        if self._level_flash_alpha > 0 and self._f_score:
            lf = self._f_score.render(self._level_flash_text, True, COL_LEVEL)
            lf.set_alpha(self._level_flash_alpha)
            surf.blit(lf, (SCREEN_W//2 - lf.get_width()//2, SCREEN_H//2 - 60))

        # ── FPS ───────────────────────────────────────────────────────────
        if show_fps and self._f_small:
            fs = self._f_small.render(f"FPS: {fps}", True, (140, 140, 140))
            surf.blit(fs, (SCREEN_W - fs.get_width() - 10, SCREEN_H - 28))
