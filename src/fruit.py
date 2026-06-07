"""
fruit.py - Fruit and Bomb game objects, drawn procedurally with pygame.
"""

from __future__ import annotations
import math, random
from typing import List, Tuple
import pygame
from settings import (
    GRAVITY, FRUIT_ARC_MIN, FRUIT_ARC_MAX,
    FRUIT_SPEED_MIN, FRUIT_SPEED_MAX,
    SCREEN_W, SCREEN_H, SPAWN_Y_OFFSET, FRUIT_DATA,
)
from src.particles import juice_burst, spark_burst, Particle


# ── Drawing helpers ────────────────────────────────────────────────────────

def _draw_apple(surf: pygame.Surface, cx: int, cy: int, r: int) -> None:
    pygame.draw.circle(surf, (200, 40, 40), (cx, cy), r)
    pygame.draw.circle(surf, (255, 100, 80), (cx - r//3, cy - r//3), r//3)
    # stem
    pygame.draw.line(surf, (100, 60, 20), (cx, cy - r), (cx + 4, cy - r - 10), 3)
    # leaf
    pts = [(cx+4, cy-r-10), (cx+14, cy-r-16), (cx+8, cy-r-5)]
    pygame.draw.polygon(surf, (60, 160, 40), pts)


def _draw_orange(surf: pygame.Surface, cx: int, cy: int, r: int) -> None:
    pygame.draw.circle(surf, (230, 130, 20), (cx, cy), r)
    pygame.draw.circle(surf, (255, 180, 60), (cx - r//3, cy - r//3), r//3)
    # segment lines
    for angle in range(0, 180, 36):
        rad = math.radians(angle)
        pygame.draw.line(surf, (200, 100, 10),
                         (cx, cy),
                         (cx + int(r*math.cos(rad)), cy + int(r*math.sin(rad))), 1)


def _draw_banana(surf: pygame.Surface, cx: int, cy: int, r: int) -> None:
    # Curved banana shape using arc
    rect = pygame.Rect(cx - r, cy - r//2, r*2, r)
    pygame.draw.arc(surf, (240, 210, 30), rect, math.radians(20), math.radians(160), r//2)
    pygame.draw.arc(surf, (255, 245, 100), rect.inflate(-6,-4),
                    math.radians(30), math.radians(150), r//4)


def _draw_mango(surf: pygame.Surface, cx: int, cy: int, r: int) -> None:
    pts = [
        (cx, cy - r),
        (cx + int(r*0.9), cy + int(r*0.3)),
        (cx, cy + r),
        (cx - int(r*0.9), cy + int(r*0.3)),
    ]
    pygame.draw.polygon(surf, (255, 160, 20), pts)
    pygame.draw.polygon(surf, (255, 210, 80),
                        [(cx-r//3, cy-r//2),(cx+r//4, cy-r//3),(cx, cy+r//4)], 0)


def _draw_watermelon(surf: pygame.Surface, cx: int, cy: int, r: int) -> None:
    pygame.draw.circle(surf, (60, 160, 60), (cx, cy), r)
    # stripes
    for i in range(-2, 3):
        x0 = cx + i * (r//3)
        pygame.draw.line(surf, (40, 120, 40), (x0, cy-r+4), (x0, cy+r-4), 2)
    # highlight
    pygame.draw.circle(surf, (120, 220, 80), (cx - r//3, cy - r//3), r//4)


def _draw_pineapple(surf: pygame.Surface, cx: int, cy: int, r: int) -> None:
    # body
    body = pygame.Rect(cx - r//2, cy - int(r*0.7), r, int(r*1.4))
    pygame.draw.ellipse(surf, (220, 190, 30), body)
    # diamond pattern
    for row in range(3):
        for col in range(2):
            bx = cx - r//3 + col*(r//2) + (row%2)*(r//4)
            by = cy - r//3 + row*(r//3)
            pygame.draw.rect(surf, (180, 140, 20), (bx, by, r//5, r//5), 1)
    # crown leaves
    for angle in range(-30, 40, 15):
        rad = math.radians(angle - 90)
        ex = cx + int(r*0.6*math.cos(rad))
        ey = cy - int(r*0.7) + int(r*0.6*math.sin(rad))
        pygame.draw.line(surf, (60, 160, 40), (cx, cy - int(r*0.7)), (ex, ey), 3)


def _draw_strawberry(surf: pygame.Surface, cx: int, cy: int, r: int) -> None:
    pts = [
        (cx, cy + r),
        (cx - r, cy - r//3),
        (cx - r//3, cy - r),
        (cx + r//3, cy - r),
        (cx + r, cy - r//3),
    ]
    pygame.draw.polygon(surf, (220, 50, 70), pts)
    # seeds
    for _ in range(8):
        sx = cx + random.randint(-r+4, r-4)
        sy = cy + random.randint(-r+4, r-4)
        pygame.draw.ellipse(surf, (240, 220, 80), (sx, sy, 4, 6))
    # leaves
    for angle in range(0, 360, 90):
        rad = math.radians(angle)
        pygame.draw.line(surf, (60, 180, 40),
                         (cx, cy - r),
                         (cx + int(r//2*math.cos(rad)), cy - r + int(r//2*math.sin(rad))), 3)


def _draw_kiwi(surf: pygame.Surface, cx: int, cy: int, r: int) -> None:
    pygame.draw.circle(surf, (80, 120, 50), (cx, cy), r)
    pygame.draw.circle(surf, (100, 160, 60), (cx, cy), r - 4)
    # inner flesh
    pygame.draw.circle(surf, (180, 200, 120), (cx, cy), r - 8)
    pygame.draw.circle(surf, (220, 190, 140), (cx, cy), r//4)
    # seeds radiating
    for angle in range(0, 360, 45):
        rad = math.radians(angle)
        sx = cx + int((r-10)*math.cos(rad))
        sy = cy + int((r-10)*math.sin(rad))
        pygame.draw.ellipse(surf, (60, 40, 20), (sx-3, sy-5, 6, 10))


DRAW_FUNCTIONS = {
    "apple":      _draw_apple,
    "orange":     _draw_orange,
    "banana":     _draw_banana,
    "mango":      _draw_mango,
    "watermelon": _draw_watermelon,
    "pineapple":  _draw_pineapple,
    "strawberry": _draw_strawberry,
    "kiwi":       _draw_kiwi,
}

# pre-build a lookup from FRUIT_DATA
FRUIT_LOOKUP = {row[0]: row for row in FRUIT_DATA}


def _make_fruit_surface(name: str, radius: int) -> pygame.Surface:
    size = (radius * 2 + 4, radius * 2 + 4)
    surf = pygame.Surface(size, pygame.SRCALPHA)
    draw_fn = DRAW_FUNCTIONS.get(name)
    if draw_fn:
        draw_fn(surf, radius + 2, radius + 2, radius)
    else:
        pygame.draw.circle(surf, (200, 200, 200), (radius + 2, radius + 2), radius)
    return surf


# ── Fruit half (post-slice) ────────────────────────────────────────────────

class FruitHalf:
    """One half of a sliced fruit flying off screen."""

    def __init__(self, x: float, y: float, surf: pygame.Surface,
                 vx: float, vy: float, spin: float) -> None:
        self.x, self.y = x, y
        self.surf = surf
        self.vx, self.vy = vx, vy
        self.spin = spin
        self.angle = 0.0
        self.alpha = 255
        self.alive = True

    def update(self) -> None:
        self.vy += GRAVITY
        self.x  += self.vx
        self.y  += self.vy
        self.angle += self.spin
        self.alpha -= 3
        if self.alpha <= 0 or self.y > SCREEN_H + 100:
            self.alive = False

    def draw(self, surf: pygame.Surface) -> None:
        rotated = pygame.transform.rotozoom(self.surf, self.angle, 1.0)
        rotated.set_alpha(max(0, int(self.alpha)))
        surf.blit(rotated, (int(self.x) - rotated.get_width()//2,
                             int(self.y) - rotated.get_height()//2))


def _make_half(full_surf: pygame.Surface, top: bool) -> pygame.Surface:
    """Clip the top or bottom half of a surface."""
    w, h = full_surf.get_size()
    half_h = h // 2
    half = pygame.Surface((w, half_h), pygame.SRCALPHA)
    src_rect = pygame.Rect(0, 0 if top else half_h, w, half_h)
    half.blit(full_surf, (0, 0), src_rect)
    return half


# ── Fruit ─────────────────────────────────────────────────────────────────

class Fruit:
    """An airborne fruit that can be sliced."""

    def __init__(self, speed_mult: float = 1.0) -> None:
        row = random.choice(FRUIT_DATA)
        self.name: str    = row[0]
        self.score: int   = row[1]
        self.radius: int  = row[2]
        self.body_col: tuple = row[3]

        # position — spawn below screen, random x
        margin = self.radius + 40
        self.x = float(random.randint(margin, SCREEN_W - margin))
        self.y = float(SCREEN_H + SPAWN_Y_OFFSET)

        vx = random.uniform(FRUIT_ARC_MIN, FRUIT_ARC_MAX)
        speed = random.uniform(FRUIT_SPEED_MIN, FRUIT_SPEED_MAX) * speed_mult
        self.vx = vx
        self.vy = -speed   # upward

        self.angle  = 0.0
        self.spin   = random.uniform(-4.0, 4.0)
        self.alive  = True
        self.sliced = False
        self._missed = False  # true when fell off without being sliced

        self._surf = _make_fruit_surface(self.name, self.radius)

    @property
    def missed(self) -> bool:
        return self._missed

    def update(self) -> Tuple[bool, List]:
        """Update physics. Returns (was_missed, [])."""
        if not self.alive:
            return False, []
        self.vy += GRAVITY
        self.x  += self.vx
        self.y  += self.vy
        self.angle += self.spin

        # fell off bottom without being sliced
        if self.y > SCREEN_H + 80 and not self.sliced:
            self.alive = False
            self._missed = True
            return True, []

        # flew off sides — remove silently
        if self.x < -120 or self.x > SCREEN_W + 120:
            self.alive = False

        return False, []

    def slice(self) -> Tuple[List["FruitHalf"], List]:
        """Slice this fruit. Returns (halves, particles)."""
        self.alive  = False
        self.sliced = True

        top_surf = _make_half(self._surf, top=True)
        bot_surf = _make_half(self._surf, top=False)

        halves = [
            FruitHalf(self.x, self.y, top_surf,
                      self.vx - 2, self.vy - 3, self.spin - 3),
            FruitHalf(self.x, self.y, bot_surf,
                      self.vx + 2, self.vy + 1, self.spin + 3),
        ]
        particles = juice_burst(self.x, self.y, self.body_col) + \
                    spark_burst(self.x, self.y, count=6)
        return halves, particles

    def draw(self, surf: pygame.Surface) -> None:
        rotated = pygame.transform.rotozoom(self._surf, self.angle, 1.0)
        surf.blit(rotated, (int(self.x) - rotated.get_width()//2,
                             int(self.y) - rotated.get_height()//2))

    def get_rect(self) -> pygame.Rect:
        return pygame.Rect(
            int(self.x) - self.radius,
            int(self.y) - self.radius,
            self.radius * 2,
            self.radius * 2,
        )


# ── Bomb ──────────────────────────────────────────────────────────────────

class Bomb:
    """A bomb that punishes the player for slicing it."""

    RADIUS = 30

    def __init__(self, speed_mult: float = 1.0) -> None:
        margin = self.RADIUS + 40
        self.x = float(random.randint(margin, SCREEN_W - margin))
        self.y = float(SCREEN_H + SPAWN_Y_OFFSET)

        speed = random.uniform(FRUIT_SPEED_MIN - 1, FRUIT_SPEED_MAX - 2) * speed_mult
        self.vx = random.uniform(FRUIT_ARC_MIN, FRUIT_ARC_MAX)
        self.vy = -speed

        self.angle = 0.0
        self.spin  = random.uniform(-3.0, 3.0)
        self.alive = True
        self.sliced = False
        self._fuse_frame = 0
        self._glow_phase = 0.0

    def update(self) -> bool:
        """Returns True if bomb fell off screen (no penalty)."""
        self.vy += GRAVITY
        self.x  += self.vx
        self.y  += self.vy
        self.angle += self.spin
        self._fuse_frame += 1
        self._glow_phase += 0.15

        if self.y > SCREEN_H + 80:
            self.alive = False
            return True
        if self.x < -120 or self.x > SCREEN_W + 120:
            self.alive = False
        return False

    def draw(self, surf: pygame.Surface) -> None:
        r = self.RADIUS
        cx, cy = int(self.x), int(self.y)

        # warning glow
        glow_r = int(r + 10 + 6 * math.sin(self._glow_phase))
        glow_surf = pygame.Surface((glow_r*2, glow_r*2), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (255, 60, 20, 60), (glow_r, glow_r), glow_r)
        surf.blit(glow_surf, (cx - glow_r, cy - glow_r))

        # body
        pygame.draw.circle(surf, (30, 30, 30), (cx, cy), r)
        pygame.draw.circle(surf, (60, 60, 60), (cx - r//4, cy - r//4), r//3)

        # fuse
        fuse_len = max(4, 14 - self._fuse_frame // 6)
        fuse_col = (255, 140, 20) if self._fuse_frame % 8 < 4 else (255, 220, 80)
        pygame.draw.line(surf, (100, 80, 40),
                         (cx + r//3, cy - r),
                         (cx + r//3 + 4, cy - r - fuse_len), 3)
        pygame.draw.circle(surf, fuse_col, (cx + r//3 + 4, cy - r - fuse_len), 4)

        # skull
        pygame.draw.circle(surf, (220, 220, 220), (cx, cy - 2), r//2)
        pygame.draw.rect(surf, (220, 220, 220), (cx - r//3, cy + 4, r//1.5, r//3))
        pygame.draw.circle(surf, (30, 30, 30), (cx - 7, cy - 4), 5)
        pygame.draw.circle(surf, (30, 30, 30), (cx + 7, cy - 4), 5)

    def get_rect(self) -> pygame.Rect:
        r = self.RADIUS
        return pygame.Rect(int(self.x)-r, int(self.y)-r, r*2, r*2)
