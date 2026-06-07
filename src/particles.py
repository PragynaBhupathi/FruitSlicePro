"""
particles.py - High-performance particle system for juice, sparks, and explosions.
"""

from __future__ import annotations
import math, random
from typing import List
import pygame
from settings import SCREEN_W, SCREEN_H


class Particle:
    """Single particle with physics and fade."""

    __slots__ = (
        "x", "y", "vx", "vy", "radius", "colour",
        "alpha", "alpha_decay", "gravity", "alive",
    )

    def __init__(
        self,
        x: float, y: float,
        vx: float, vy: float,
        radius: float,
        colour: tuple,
        lifetime_ms: int,
        gravity: float = 0.12,
    ) -> None:
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.radius = radius
        self.colour = colour
        self.alpha = 255
        self.alpha_decay = 255 / max(1, lifetime_ms / 16.67)  # per frame @60fps
        self.gravity = gravity
        self.alive = True

    def update(self) -> None:
        self.vy += self.gravity
        self.x  += self.vx
        self.y  += self.vy
        self.vx *= 0.97
        self.alpha -= self.alpha_decay
        self.radius = max(0.5, self.radius * 0.98)
        if self.alpha <= 0 or self.y > SCREEN_H + 60:
            self.alive = False

    def draw(self, surf: pygame.Surface) -> None:
        a = max(0, min(255, int(self.alpha)))
        r = max(1, int(self.radius))
        tmp = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(tmp, (*self.colour, a), (r, r), r)
        surf.blit(tmp, (int(self.x) - r, int(self.y) - r))


class ScorePopup:
    """Floating score text that rises and fades."""

    def __init__(self, x: float, y: float, text: str,
                 colour: tuple = (255, 230, 80), font: pygame.font.Font | None = None) -> None:
        self.x, self.y = x, y
        self.text = text
        self.colour = colour
        self.font = font
        self.alpha = 255
        self.vy = -1.8
        self.alive = True
        self._surf: pygame.Surface | None = None

    def _render(self) -> None:
        if self.font is None:
            return
        self._surf = self.font.render(self.text, True, self.colour)

    def update(self) -> None:
        self.y  += self.vy
        self.vy *= 0.97
        self.alpha -= 4.5
        if self.alpha <= 0:
            self.alive = False

    def draw(self, surf: pygame.Surface) -> None:
        if self._surf is None:
            self._render()
        if self._surf is None:
            return
        a = max(0, min(255, int(self.alpha)))
        tmp = self._surf.copy()
        tmp.set_alpha(a)
        surf.blit(tmp, (int(self.x) - tmp.get_width() // 2, int(self.y)))


class ComboPopup(ScorePopup):
    """Larger, coloured combo announcement."""

    def __init__(self, x: float, y: float, text: str,
                 colour: tuple = (255, 140, 40), font: pygame.font.Font | None = None) -> None:
        super().__init__(x, y, text, colour, font)
        self.scale = 1.0
        self.scale_vel = 0.04

    def update(self) -> None:
        super().update()
        if self.scale < 1.8:
            self.scale += self.scale_vel
            self.scale_vel *= 0.85

    def draw(self, surf: pygame.Surface) -> None:
        if self._surf is None:
            self._render()
        if self._surf is None:
            return
        a = max(0, min(255, int(self.alpha)))
        w = int(self._surf.get_width() * self.scale)
        h = int(self._surf.get_height() * self.scale)
        if w < 1 or h < 1:
            return
        scaled = pygame.transform.smoothscale(self._surf, (w, h))
        scaled.set_alpha(a)
        surf.blit(scaled, (int(self.x) - w // 2, int(self.y) - h // 2))


class AchievementPopup:
    """Slide-in achievement notification."""

    DURATION_MS = 3500

    def __init__(self, text: str, font_small: pygame.font.Font,
                 font_big: pygame.font.Font) -> None:
        self.title_surf = font_small.render("ACHIEVEMENT UNLOCKED", True, (255, 220, 80))
        self.body_surf  = font_big.render(text, True, (255, 255, 255))
        self.alive = True
        self._timer = 0
        self._x = SCREEN_W + 10          # starts off-screen right
        self._target_x = SCREEN_W - 360
        self._y = SCREEN_H - 110

    def update(self, dt_ms: float) -> None:
        self._timer += dt_ms
        # slide in
        self._x += (self._target_x - self._x) * 0.12
        if self._timer > self.DURATION_MS:
            self.alive = False

    def draw(self, surf: pygame.Surface) -> None:
        alpha = 255
        remaining = self.DURATION_MS - self._timer
        if remaining < 500:
            alpha = int(255 * remaining / 500)
        panel = pygame.Surface((350, 80), pygame.SRCALPHA)
        panel.fill((20, 20, 40, 200))
        pygame.draw.rect(panel, (255, 220, 80), (0, 0, 4, 80))
        panel.set_alpha(alpha)
        surf.blit(panel, (int(self._x), self._y))
        tmp = self.title_surf.copy(); tmp.set_alpha(alpha)
        surf.blit(tmp, (int(self._x) + 14, self._y + 8))
        tmp2 = self.body_surf.copy(); tmp2.set_alpha(alpha)
        surf.blit(tmp2, (int(self._x) + 14, self._y + 38))


# ── Factory helpers ────────────────────────────────────────────────────────

def juice_burst(x: float, y: float, colour: tuple, count: int = 18) -> List[Particle]:
    """Colourful juice droplets exploding outward."""
    particles = []
    for _ in range(count):
        angle = random.uniform(0, math.tau)
        speed = random.uniform(2.5, 9.0)
        r = random.randint(3, 8)
        lt = random.randint(400, 900)
        jitter = (
            max(0, min(255, colour[0] + random.randint(-40, 40))),
            max(0, min(255, colour[1] + random.randint(-40, 40))),
            max(0, min(255, colour[2] + random.randint(-40, 40))),
        )
        particles.append(Particle(
            x, y,
            math.cos(angle) * speed,
            math.sin(angle) * speed,
            r, jitter, lt,
            gravity=0.18,
        ))
    return particles


def spark_burst(x: float, y: float, count: int = 12) -> List[Particle]:
    """White-yellow sparks."""
    particles = []
    for _ in range(count):
        angle = random.uniform(0, math.tau)
        speed = random.uniform(3.0, 11.0)
        col = random.choice([(255, 255, 200), (255, 220, 80), (255, 180, 40)])
        particles.append(Particle(
            x, y,
            math.cos(angle) * speed,
            math.sin(angle) * speed,
            random.uniform(1.5, 3.5), col,
            random.randint(200, 500),
            gravity=0.25,
        ))
    return particles


def explosion_burst(x: float, y: float, count: int = 40) -> List[Particle]:
    """Large explosion for bombs."""
    particles = []
    for _ in range(count):
        angle = random.uniform(0, math.tau)
        speed = random.uniform(2.0, 14.0)
        col = random.choice([
            (255, 80, 20), (255, 160, 40), (255, 220, 80),
            (255, 255, 200), (200, 200, 200),
        ])
        lt = random.randint(300, 800)
        particles.append(Particle(
            x, y,
            math.cos(angle) * speed,
            math.sin(angle) * speed,
            random.uniform(3.0, 12.0), col, lt,
            gravity=0.22,
        ))
    return particles
