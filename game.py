"""
game.py - Core gameplay state: spawning, slicing, combo, lives, scoring.
"""

from __future__ import annotations
import math, random, time
from typing import List, Tuple, Optional
import pygame

from settings import (
    SCREEN_W, SCREEN_H, FPS, MAX_LIVES,
    GRAVITY, SLICE_DETECT_DIST,
    COMBO_WINDOW_MS, COMBO_BONUS_BASE,
    LEVEL_SCORE_THRESHOLDS,
    BASE_SPAWN_INTERVAL_MS, MIN_SPAWN_INTERVAL_MS,
    BOMB_CHANCE_BASE, BOMB_CHANCE_PER_LEVEL,
    COL_SCORE, COL_COMBO,
)
from src.fruit     import Fruit, Bomb, FruitHalf
from src.particles import (
    Particle, ScorePopup, ComboPopup,
    juice_burst, spark_burst, explosion_burst,
)
from src.effects   import ScreenShake, SliceTrail
from src.ui        import HUD
from src.achievements import AchievementManager


class GameSession:
    """
    Manages one play session: spawning, physics, slicing, scoring.
    Call update() and draw() each frame from the Game orchestrator.
    """

    def __init__(self, fonts: dict, audio,
                 achievement_mgr: AchievementManager,
                 high_scores: dict) -> None:
        self._fonts = fonts
        self._audio = audio
        self._achievements = achievement_mgr
        self._high_scores  = high_scores

        # state
        self.score:       int  = 0
        self.lives:       int  = MAX_LIVES
        self.level:       int  = 1
        self.combo:       int  = 0
        self.best_combo:  int  = 0
        self.fruits_sliced: int = 0
        self.fruits_missed: int = 0
        self.bombs_hit:   int  = 0
        self.game_over:   bool = False

        # objects
        self._fruits:    List[Fruit]      = []
        self._bombs:     List[Bomb]       = []
        self._halves:    List[FruitHalf]  = []
        self._particles: List[Particle]   = []
        self._popups:    List[ScorePopup] = []

        # slicing trail
        self._trail      = SliceTrail()
        self._shake      = ScreenShake()
        self._hud        = HUD(fonts)

        # timing
        self._last_spawn_ms: int = 0
        self._last_slice_ms: int = 0
        self._combo_reset_ms: int = 0

        # mouse
        self._mouse_prev: Optional[Tuple[int, int]] = None
        self._slicing = False

    # ── Helpers ────────────────────────────────────────────────────────────

    def _spawn_interval(self) -> int:
        lvl = self.level - 1
        interval = BASE_SPAWN_INTERVAL_MS - lvl * 80
        return max(MIN_SPAWN_INTERVAL_MS, interval)

    def _speed_mult(self) -> float:
        return 1.0 + (self.level - 1) * 0.07

    def _bomb_chance(self) -> float:
        return min(0.35, BOMB_CHANCE_BASE + self.level * BOMB_CHANCE_PER_LEVEL)

    def _update_level(self) -> None:
        for i, threshold in enumerate(LEVEL_SCORE_THRESHOLDS[1:], start=1):
            if self.score < threshold:
                new_level = i
                break
        else:
            new_level = len(LEVEL_SCORE_THRESHOLDS) - 1

        if new_level > self.level:
            self.level = new_level
            self._hud.trigger_level_up(self.level)
            self._audio.play_sfx("level_up")
            self._achievements.check("level_5") if self.level >= 5 else None

    def _add_score(self, pts: int, x: float, y: float,
                   colour: tuple = COL_SCORE) -> None:
        self.score += pts
        f = self._fonts.get("popup")
        self._popups.append(ScorePopup(x, y - 20, f"+{pts}", colour, f))

    def _reset_combo(self) -> None:
        self.combo = 0

    def _handle_combo(self, now_ms: int) -> None:
        if now_ms - self._last_slice_ms < COMBO_WINDOW_MS:
            self.combo += 1
        else:
            self.combo = 1
        self._last_slice_ms = now_ms
        self._combo_reset_ms = now_ms + COMBO_WINDOW_MS + 100

        if self.combo > self.best_combo:
            self.best_combo = self.combo

        if self.combo >= 2:
            bonus = COMBO_BONUS_BASE * (self.combo - 1)
            self.score += bonus
            self._hud.trigger_combo_bump()
            self._audio.play_sfx("combo")
            f = self._fonts.get("combo_popup")
            self._popups.append(
                ComboPopup(SCREEN_W//2, SCREEN_H//2 - 60,
                           f"×{self.combo} COMBO  +{bonus}",
                           COL_COMBO, f)
            )
            # achievements
            if self.combo >= 5:
                self._achievements.check("combo_5")
            if self.combo >= 10:
                self._achievements.check("combo_10")

    # ── Slice detection ────────────────────────────────────────────────────

    def _check_slice(self, p1: Tuple[int,int], p2: Tuple[int,int],
                     now_ms: int) -> None:
        """Test segment p1→p2 against all fruits and bombs."""
        sliced_this_sweep = 0

        for fruit in self._fruits:
            if not fruit.alive:
                continue
            if _segment_circle_dist(p1, p2, (fruit.x, fruit.y)) < SLICE_DETECT_DIST:
                halves, parts = fruit.slice()
                self._halves   += halves
                self._particles += parts

                pts = fruit.score
                self._add_score(pts, fruit.x, fruit.y)
                self._handle_combo(now_ms)
                self._audio.play_sfx("slice")
                self.fruits_sliced += 1
                sliced_this_sweep  += 1

                # achievements
                self._achievements.check("first_slice")
                if self.fruits_sliced >= 10:
                    self._achievements.check("slice_10")
                if self.fruits_sliced >= 100:
                    self._achievements.check("slice_100")
                if self.fruits_sliced >= 500:
                    self._achievements.check("slice_500")
                if self.score >= 500:
                    self._achievements.check("score_500")
                if self.score >= 1000:
                    self._achievements.check("score_1000")

        for bomb in self._bombs:
            if not bomb.alive:
                continue
            if _segment_circle_dist(p1, p2, (bomb.x, bomb.y)) < SLICE_DETECT_DIST + 4:
                bomb.alive  = False
                bomb.sliced = True
                self._particles += explosion_burst(bomb.x, bomb.y)
                self._shake.add(0.8)
                self._audio.play_sfx("explosion")
                self.lives = max(0, self.lives - 1)
                self.bombs_hit += 1
                self._reset_combo()
                f = self._fonts.get("popup")
                self._popups.append(
                    ScorePopup(bomb.x, bomb.y - 20, "BOMB!", (255,60,60), f)
                )
                if self.lives <= 0:
                    self._trigger_game_over()

    # ── Spawning ───────────────────────────────────────────────────────────

    def _try_spawn(self, now_ms: int) -> None:
        if now_ms - self._last_spawn_ms < self._spawn_interval():
            return
        self._last_spawn_ms = now_ms

        # occasionally spawn 2 at once at higher levels
        count = 2 if self.level >= 4 and random.random() < 0.3 else 1
        for _ in range(count):
            if random.random() < self._bomb_chance():
                self._bombs.append(Bomb(self._speed_mult()))
            else:
                self._fruits.append(Fruit(self._speed_mult()))

    # ── Game Over ──────────────────────────────────────────────────────────

    def _trigger_game_over(self) -> None:
        self.game_over = True
        self._audio.play_sfx("game_over")
        self._audio.stop_bg()

        # update high scores
        if self.score > self._high_scores.get("high_score", 0):
            self._high_scores["high_score"] = self.score
        if self.best_combo > self._high_scores.get("top_combo", 0):
            self._high_scores["top_combo"] = self.best_combo
        self._high_scores["total_sliced"] = (
            self._high_scores.get("total_sliced", 0) + self.fruits_sliced
        )

    @property
    def accuracy(self) -> float:
        total = self.fruits_sliced + self.fruits_missed
        return (self.fruits_sliced / total * 100) if total else 0.0

    def get_stats(self) -> dict:
        return {
            "score":         self.score,
            "high_score":    self._high_scores.get("high_score", 0),
            "best_combo":    self.best_combo,
            "fruits_sliced": self.fruits_sliced,
            "accuracy":      self.accuracy,
        }

    # ── Update ─────────────────────────────────────────────────────────────

    def handle_event(self, ev: pygame.event.Event) -> None:
        now_ms = pygame.time.get_ticks()
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            self._slicing = True
            self._mouse_prev = ev.pos
            self._trail.add_point(*ev.pos, now_ms)
        if ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
            self._slicing = False
            self._mouse_prev = None
        if ev.type == pygame.MOUSEMOTION and self._slicing:
            self._trail.add_point(*ev.pos, now_ms)
            if self._mouse_prev:
                self._check_slice(self._mouse_prev, ev.pos, now_ms)
            self._mouse_prev = ev.pos

    def update(self, dt_ms: float) -> None:
        if self.game_over:
            return

        now_ms = pygame.time.get_ticks()

        # reset combo if idle too long
        if self.combo > 0 and now_ms > self._combo_reset_ms:
            self._reset_combo()

        # spawn
        self._try_spawn(now_ms)

        # update fruits
        for fruit in self._fruits:
            missed, _ = fruit.update()
            if missed:
                self.fruits_missed += 1
                self.lives = max(0, self.lives - 1)
                self._audio.play_sfx("miss")
                self._reset_combo()
                f = self._fonts.get("popup")
                self._popups.append(ScorePopup(
                    fruit.x, SCREEN_H - 60, "MISS!", (255,80,80), f))
                if self.lives <= 0:
                    self._trigger_game_over()
        self._fruits = [f for f in self._fruits if f.alive]

        # update bombs
        for bomb in self._bombs:
            bomb.update()
        self._bombs = [b for b in self._bombs if b.alive]

        # update halves
        for h in self._halves:
            h.update()
        self._halves = [h for h in self._halves if h.alive]

        # update particles
        for p in self._particles:
            p.update()
        self._particles = [p for p in self._particles if p.alive]

        # update popups
        for p in self._popups:
            p.update()
        self._popups = [p for p in self._popups if p.alive]

        # level
        self._update_level()

        # hud
        self._hud.update()

        # achievements
        self._achievements.update(dt_ms)

        # screen shake
        self._shake.update()

    def draw(self, surf: pygame.Surface, show_fps: bool, fps: int) -> None:
        now_ms = pygame.time.get_ticks()

        # draw objects
        for h in self._halves:
            h.draw(surf)
        for fruit in self._fruits:
            fruit.draw(surf)
        for bomb in self._bombs:
            bomb.draw(surf)
        for p in self._particles:
            p.draw(surf)
        for p in self._popups:
            p.draw(surf)

        # trail
        self._trail.draw(surf, now_ms)

        # HUD
        self._hud.draw(surf, self.score,
                       self._high_scores.get("high_score", 0),
                       self.lives, self.combo, self.level,
                       fps, show_fps)

        # achievements
        self._achievements.draw(surf)


# ── Geometry helper ────────────────────────────────────────────────────────

def _segment_circle_dist(p1: Tuple, p2: Tuple, centre: Tuple) -> float:
    """Minimum distance from point *centre* to segment *p1*→*p2*."""
    ax, ay = p1
    bx, by = p2
    cx, cy = centre
    dx, dy = bx - ax, by - ay
    lenSq  = dx*dx + dy*dy
    if lenSq == 0:
        return math.hypot(cx - ax, cy - ay)
    t = max(0.0, min(1.0, ((cx-ax)*dx + (cy-ay)*dy) / lenSq))
    px = ax + t*dx - cx
    py = ay + t*dy - cy
    return math.hypot(px, py)
