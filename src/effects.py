"""
effects.py - Visual effects: screen shake, slice trail, gradient bg, transitions.
"""

from __future__ import annotations
import math, random
from typing import List, Tuple
import pygame
from settings import (
    SCREEN_W, SCREEN_H,
    COL_BG_TOP, COL_BG_BOT,
    COL_TRAIL, COL_TRAIL_GLOW,
    TRAIL_MAX_POINTS, TRAIL_THICKNESS_MAX, TRAIL_LIFETIME_MS,
)


# ── Background ─────────────────────────────────────────────────────────────

def _lerp_colour(a: tuple, b: tuple, t: float) -> tuple:
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw_gradient_background(surf: pygame.Surface, scroll: float = 0.0) -> None:
    """Draw a vertical gradient with a subtle animated nebula."""
    w, h = surf.get_size()
    for y in range(h):
        t = y / h
        col = _lerp_colour(COL_BG_TOP, COL_BG_BOT, t)
        pygame.draw.line(surf, col, (0, y), (w, y))


class StarField:
    """Scrolling parallax star background."""

    def __init__(self, count: int = 120) -> None:
        self._stars = [
            (random.uniform(0, SCREEN_W),
             random.uniform(0, SCREEN_H),
             random.uniform(0.5, 2.5),   # radius
             random.uniform(100, 255),   # brightness
             random.uniform(0.02, 0.08)) # twinkle speed
            for _ in range(count)
        ]
        self._phase = 0.0

    def update(self) -> None:
        self._phase += 0.04

    def draw(self, surf: pygame.Surface) -> None:
        for x, y, r, bright, spd in self._stars:
            alpha = int(bright * (0.6 + 0.4 * math.sin(self._phase * spd * 10 + x)))
            col = (alpha, alpha, min(255, alpha + 40))
            pygame.draw.circle(surf, col, (int(x), int(y)), int(r))


# ── Screen shake ───────────────────────────────────────────────────────────

class ScreenShake:
    """Applies a random offset to the display surface."""

    def __init__(self) -> None:
        self._trauma:  float = 0.0
        self._offset_x = 0
        self._offset_y = 0

    def add(self, trauma: float) -> None:
        self._trauma = min(1.0, self._trauma + trauma)

    def update(self) -> Tuple[int, int]:
        if self._trauma > 0:
            self._trauma -= 0.04
            mag = self._trauma ** 2
            self._offset_x = int(random.uniform(-1, 1) * 20 * mag)
            self._offset_y = int(random.uniform(-1, 1) * 20 * mag)
        else:
            self._offset_x = self._offset_y = 0
        return self._offset_x, self._offset_y


# ── Slice trail ────────────────────────────────────────────────────────────

class SliceTrail:
    """Renders a glowing, fading sword trail."""

    def __init__(self) -> None:
        # each entry: (x, y, timestamp_ms)
        self._points: List[Tuple[float, float, int]] = []

    def add_point(self, x: float, y: float, now_ms: int) -> None:
        self._points.append((x, y, now_ms))
        # trim old
        cutoff = now_ms - TRAIL_LIFETIME_MS
        self._points = [(px, py, t) for px, py, t in self._points if t > cutoff]
        if len(self._points) > TRAIL_MAX_POINTS:
            self._points = self._points[-TRAIL_MAX_POINTS:]

    def clear(self) -> None:
        self._points.clear()

    def draw(self, surf: pygame.Surface, now_ms: int) -> None:
        pts = [(px, py, t) for px, py, t in self._points
               if now_ms - t < TRAIL_LIFETIME_MS]
        if len(pts) < 2:
            return

        cutoff = now_ms - TRAIL_LIFETIME_MS

        for i in range(1, len(pts)):
            x0, y0, t0 = pts[i-1]
            x1, y1, t1 = pts[i]
            age_ratio = max(0.0, (t1 - cutoff) / TRAIL_LIFETIME_MS)
            alpha = int(age_ratio * 220)
            thickness = max(1, int(TRAIL_THICKNESS_MAX * age_ratio))

            # glow layer (wider, dimmer)
            if thickness > 1:
                glow_surf = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
                pygame.draw.line(glow_surf, (*COL_TRAIL_GLOW, alpha // 3),
                                 (int(x0), int(y0)), (int(x1), int(y1)),
                                 thickness + 6)
                surf.blit(glow_surf, (0, 0))

            # core trail
            trail_surf = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
            pygame.draw.line(trail_surf, (*COL_TRAIL, alpha),
                             (int(x0), int(y0)), (int(x1), int(y1)),
                             thickness)
            surf.blit(trail_surf, (0, 0))


# ── Fade transition ────────────────────────────────────────────────────────

class FadeTransition:
    """Full-screen fade to/from black."""

    def __init__(self) -> None:
        self._alpha   = 0
        self._fading_in  = False
        self._fading_out = False
        self._speed   = 8
        self.done     = False

    def fade_out(self, speed: int = 8) -> None:
        self._alpha = 0
        self._fading_out = True
        self._fading_in  = False
        self._speed = speed
        self.done   = False

    def fade_in(self, speed: int = 8) -> None:
        self._alpha = 255
        self._fading_in  = True
        self._fading_out = False
        self._speed = speed
        self.done   = False

    def update(self) -> None:
        if self._fading_out:
            self._alpha = min(255, self._alpha + self._speed)
            if self._alpha >= 255:
                self._fading_out = False
                self.done = True
        elif self._fading_in:
            self._alpha = max(0, self._alpha - self._speed)
            if self._alpha <= 0:
                self._fading_in = False
                self.done = True

    def draw(self, surf: pygame.Surface) -> None:
        if self._alpha > 0:
            overlay = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, self._alpha))
            surf.blit(overlay, (0, 0))

    @property
    def active(self) -> bool:
        return self._fading_in or self._fading_out
