"""
menu.py - All menu screens: Main, Settings, High Scores, Game Over, Pause.
"""

from __future__ import annotations
import math, pygame
from typing import Callable, Dict, List, Optional
from settings import SCREEN_W, SCREEN_H, MAX_LIVES


# ── Palette ────────────────────────────────────────────────────────────────
_ACCENT   = (255, 200, 50)
_BTN_NORM = (40,  35,  70)
_BTN_HOV  = (70,  55, 120)
_BTN_CLK  = (255, 180, 30)
_TEXT     = (255, 255, 255)
_DIM      = (160, 150, 180)


# ── Button widget ──────────────────────────────────────────────────────────

class Button:
    H = 58
    W = 320

    def __init__(self, cx: int, cy: int, label: str,
                 font: pygame.font.Font,
                 w: int = W, h: int = H,
                 colour: tuple = _BTN_NORM) -> None:
        self.rect   = pygame.Rect(0, 0, w, h)
        self.rect.center = (cx, cy)
        self.label  = label
        self._font  = font
        self._col   = colour
        self._hov   = False
        self._click = False
        self._scale = 1.0

    def handle_event(self, ev: pygame.event.Event) -> bool:
        """Returns True when button is clicked."""
        if ev.type == pygame.MOUSEMOTION:
            self._hov = self.rect.collidepoint(ev.pos)
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            if self.rect.collidepoint(ev.pos):
                self._click = True
                self._scale = 0.92
                return True
        if ev.type == pygame.MOUSEBUTTONUP:
            self._click = False
        return False

    def update(self) -> None:
        target = 1.05 if self._hov else 1.0
        self._scale += (target - self._scale) * 0.15

    def draw(self, surf: pygame.Surface) -> None:
        col = _BTN_CLK if self._click else (_BTN_HOV if self._hov else self._col)
        sc = self._scale
        w = int(self.rect.w * sc)
        h = int(self.rect.h * sc)
        r = pygame.Rect(0, 0, w, h)
        r.center = self.rect.center
        pygame.draw.rect(surf, col, r, border_radius=14)
        # border
        border_col = _ACCENT if self._hov else (80, 70, 120)
        pygame.draw.rect(surf, border_col, r, 2, border_radius=14)
        # label
        txt = self._font.render(self.label, True, _TEXT)
        surf.blit(txt, (r.centerx - txt.get_width()//2,
                        r.centery - txt.get_height()//2))


# ── Slider widget ──────────────────────────────────────────────────────────

class Slider:
    H = 12
    W = 280

    def __init__(self, cx: int, cy: int, value: float,
                 label: str, font: pygame.font.Font) -> None:
        self.rect  = pygame.Rect(cx - self.W//2, cy - self.H//2, self.W, self.H)
        self.value = max(0.0, min(1.0, value))
        self.label = label
        self._font = font
        self._drag = False

    def handle_event(self, ev: pygame.event.Event) -> bool:
        """Returns True if value changed."""
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            if self.rect.collidepoint(ev.pos):
                self._drag = True
        if ev.type == pygame.MOUSEBUTTONUP:
            self._drag = False
        if ev.type == pygame.MOUSEMOTION and self._drag:
            t = (ev.pos[0] - self.rect.x) / self.rect.w
            self.value = max(0.0, min(1.0, t))
            return True
        return False

    def draw(self, surf: pygame.Surface) -> None:
        lbl = self._font.render(
            f"{self.label}: {int(self.value*100)}%", True, _TEXT)
        surf.blit(lbl, (self.rect.x, self.rect.y - 26))
        # track
        pygame.draw.rect(surf, (60, 50, 90), self.rect, border_radius=6)
        # fill
        fill = pygame.Rect(self.rect.x, self.rect.y,
                           int(self.rect.w * self.value), self.rect.h)
        pygame.draw.rect(surf, _ACCENT, fill, border_radius=6)
        # knob
        kx = self.rect.x + int(self.rect.w * self.value)
        pygame.draw.circle(surf, (255, 255, 255), (kx, self.rect.centery), 11)
        pygame.draw.circle(surf, _ACCENT, (kx, self.rect.centery), 7)


# ── Animated background particles ─────────────────────────────────────────

class MenuParticle:
    def __init__(self) -> None:
        import random
        self.x = float(random.randint(0, SCREEN_W))
        self.y = float(random.randint(0, SCREEN_H))
        self.vy = random.uniform(-0.5, -1.5)
        self.vx = random.uniform(-0.3, 0.3)
        self.r  = random.uniform(1, 4)
        self.alpha = random.randint(60, 180)
        self.col = random.choice([
            (255, 200, 80), (100, 200, 255), (200, 100, 255),
            (255, 100, 150), (100, 255, 180),
        ])

    def update(self) -> None:
        self.x += self.vx
        self.y += self.vy
        if self.y < -10:
            self.__init__()

    def draw(self, surf: pygame.Surface) -> None:
        r = max(1, int(self.r))
        tmp = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
        pygame.draw.circle(tmp, (*self.col, self.alpha), (r, r), r)
        surf.blit(tmp, (int(self.x)-r, int(self.y)-r))


# ── Base screen ────────────────────────────────────────────────────────────

class BaseScreen:
    def __init__(self, fonts: dict) -> None:
        self._fonts = fonts
        self._particles = [MenuParticle() for _ in range(80)]
        self._phase = 0.0

    def _update_particles(self) -> None:
        for p in self._particles:
            p.update()
        self._phase += 0.02

    def _draw_particles(self, surf: pygame.Surface) -> None:
        for p in self._particles:
            p.draw(surf)

    def _draw_title(self, surf: pygame.Surface, text: str,
                    y: int, colour: tuple = _ACCENT) -> None:
        f = self._fonts.get("title")
        if f:
            s = f.render(text, True, colour)
            surf.blit(s, (SCREEN_W//2 - s.get_width()//2, y))

    def _draw_subtitle(self, surf: pygame.Surface, text: str, y: int) -> None:
        f = self._fonts.get("subtitle")
        if not f:
            return
        s = f.render(text, True, _DIM)
        surf.blit(s, (SCREEN_W//2 - s.get_width()//2, y))


# ── Main Menu ──────────────────────────────────────────────────────────────

class MainMenu(BaseScreen):
    def __init__(self, fonts: dict,
                 on_start: Callable,
                 on_scores: Callable,
                 on_settings: Callable,
                 on_exit: Callable) -> None:
        super().__init__(fonts)
        btn_font = fonts.get("btn")
        cx = SCREEN_W // 2

        self._buttons = [
            ("start",    Button(cx, 310, "▶  PLAY",        btn_font)),
            ("scores",   Button(cx, 390, "🏆  HIGH SCORES", btn_font)),
            ("settings", Button(cx, 470, "⚙  SETTINGS",    btn_font)),
            ("exit",     Button(cx, 560, "✕  EXIT",         btn_font,
                                colour=(70, 30, 40))),
        ]
        self._callbacks = {
            "start":    on_start,
            "scores":   on_scores,
            "settings": on_settings,
            "exit":     on_exit,
        }
        self._title_y = SCREEN_H   # animates in
        self._alpha   = 0

    def handle_event(self, ev: pygame.event.Event) -> None:
        for name, btn in self._buttons:
            if btn.handle_event(ev):
                self._callbacks[name]()

    def update(self) -> None:
        self._update_particles()
        self._title_y += (130 - self._title_y) * 0.08
        self._alpha = min(255, self._alpha + 6)
        for _, b in self._buttons:
            b.update()

    def draw(self, surf: pygame.Surface) -> None:
        self._draw_particles(surf)

        # title glow
        f = self._fonts.get("title")
        if f:
            glow = f.render("FRUIT SLICE PRO", True, (255, 160, 20))
            glow.set_alpha(40)
            for dx, dy in [(-3, 0), (3, 0), (0, -3), (0, 3)]:
                surf.blit(glow, (SCREEN_W//2 - glow.get_width()//2 + dx,
                                 int(self._title_y) + dy))
            title = f.render("FRUIT SLICE PRO", True, _ACCENT)
            title.set_alpha(self._alpha)
            surf.blit(title, (SCREEN_W//2 - title.get_width()//2, int(self._title_y)))

        sub = self._fonts.get("subtitle")
        if sub:
            s = sub.render("Slice • Combo • Survive", True, _DIM)
            s.set_alpha(self._alpha)
            surf.blit(s, (SCREEN_W//2 - s.get_width()//2, int(self._title_y) + 76))

        for _, b in self._buttons:
            b.draw(surf)


# ── High Scores ────────────────────────────────────────────────────────────

class HighScoreScreen(BaseScreen):
    def __init__(self, fonts: dict, scores: dict,
                 on_back: Callable) -> None:
        super().__init__(fonts)
        self._scores = scores
        self._back_btn = Button(SCREEN_W//2, SCREEN_H - 80, "← BACK",
                                fonts.get("btn"))

    def handle_event(self, ev: pygame.event.Event,
                     on_back: Callable) -> None:
        if self._back_btn.handle_event(ev):
            on_back()

    def update(self) -> None:
        self._update_particles()
        self._back_btn.update()

    def draw(self, surf: pygame.Surface) -> None:
        self._draw_particles(surf)
        self._draw_title(surf, "HIGH SCORES", 80)

        rows = [
            ("Best Score",    f"{self._scores.get('high_score', 0):,}"),
            ("Best Combo",    f"×{self._scores.get('top_combo', 0)}"),
            ("Total Sliced",  str(self._scores.get('total_sliced', 0))),
        ]
        f = self._fonts.get("subtitle")
        sm = self._fonts.get("small")
        if f and sm:
            for i, (label, val) in enumerate(rows):
                y = 200 + i * 90
                lbl_s = sm.render(label, True, _DIM)
                val_s = f.render(val, True, _ACCENT)
                surf.blit(lbl_s, (SCREEN_W//2 - 200, y))
                surf.blit(val_s, (SCREEN_W//2 + 200 - val_s.get_width(), y))
                pygame.draw.line(surf, (60, 50, 90),
                                 (SCREEN_W//2 - 200, y + 60),
                                 (SCREEN_W//2 + 200, y + 60), 1)

        self._back_btn.draw(surf)


# ── Settings ───────────────────────────────────────────────────────────────

class SettingsScreen(BaseScreen):
    def __init__(self, fonts: dict, settings: dict,
                 on_back: Callable,
                 on_change: Callable) -> None:
        super().__init__(fonts)
        btn_f = fonts.get("btn")
        sm_f  = fonts.get("small")
        cx    = SCREEN_W // 2

        self._music_slider  = Slider(cx, 260, settings.get("music_vol", 0.5),
                                     "Music Volume", sm_f)
        self._sfx_slider    = Slider(cx, 360, settings.get("sfx_vol",  0.7),
                                     "SFX Volume", sm_f)
        self._back_btn  = Button(cx, SCREEN_H - 80, "← BACK",   btn_f)
        self._fps_btn   = Button(cx, 460, "", btn_f, w=280)
        self._fs_btn    = Button(cx, 530, "", btn_f, w=280)

        self._settings  = settings
        self._on_change = on_change
        self._on_back   = on_back

        self._fps_label   = ""
        self._fs_label    = ""
        self._update_labels()

    def _update_labels(self) -> None:
        self._fps_btn.label = (
            "FPS Counter: ON" if self._settings.get("show_fps") else "FPS Counter: OFF"
        )
        self._fs_btn.label = (
            "Fullscreen: ON" if self._settings.get("fullscreen") else "Fullscreen: OFF"
        )

    def handle_event(self, ev: pygame.event.Event) -> None:
        changed = False
        if self._music_slider.handle_event(ev):
            self._settings["music_vol"] = self._music_slider.value
            changed = True
        if self._sfx_slider.handle_event(ev):
            self._settings["sfx_vol"] = self._sfx_slider.value
            changed = True
        if self._fps_btn.handle_event(ev):
            self._settings["show_fps"] = not self._settings.get("show_fps", False)
            self._update_labels()
            changed = True
        if self._fs_btn.handle_event(ev):
            self._settings["fullscreen"] = not self._settings.get("fullscreen", False)
            self._update_labels()
            changed = True
        if self._back_btn.handle_event(ev):
            self._on_back()
        if changed:
            self._on_change(self._settings)

    def update(self) -> None:
        self._update_particles()
        for w in [self._back_btn, self._fps_btn, self._fs_btn]:
            w.update()

    def draw(self, surf: pygame.Surface) -> None:
        self._draw_particles(surf)
        self._draw_title(surf, "SETTINGS", 80)
        self._music_slider.draw(surf)
        self._sfx_slider.draw(surf)
        self._fps_btn.draw(surf)
        self._fs_btn.draw(surf)
        self._back_btn.draw(surf)


# ── Game Over ──────────────────────────────────────────────────────────────

class GameOverScreen(BaseScreen):
    def __init__(self, fonts: dict, stats: dict,
                 on_restart: Callable,
                 on_menu: Callable,
                 on_exit: Callable) -> None:
        super().__init__(fonts)
        cx = SCREEN_W // 2
        btn_f = fonts.get("btn")
        self._buttons = [
            ("restart", Button(cx, 500, "↺  PLAY AGAIN", btn_f)),
            ("menu",    Button(cx, 580, "⌂  MAIN MENU",  btn_f)),
            ("exit",    Button(cx, 660, "✕  EXIT",        btn_f, colour=(70,30,40))),
        ]
        self._callbacks = {"restart": on_restart, "menu": on_menu, "exit": on_exit}
        self._stats = stats
        self._alpha = 0

    def handle_event(self, ev: pygame.event.Event) -> None:
        for name, btn in self._buttons:
            if btn.handle_event(ev):
                self._callbacks[name]()

    def update(self) -> None:
        self._update_particles()
        self._alpha = min(255, self._alpha + 5)
        for _, b in self._buttons:
            b.update()

    def draw(self, surf: pygame.Surface) -> None:
        self._draw_particles(surf)
        f_title = self._fonts.get("title")
        f_sub   = self._fonts.get("subtitle")
        f_sm    = self._fonts.get("small")

        if f_title:
            go = f_title.render("GAME OVER", True, (255, 60, 60))
            go.set_alpha(self._alpha)
            surf.blit(go, (SCREEN_W//2 - go.get_width()//2, 70))

        stats_rows = [
            ("Score",        f"{self._stats.get('score', 0):,}"),
            ("High Score",   f"{self._stats.get('high_score', 0):,}"),
            ("Best Combo",   f"×{self._stats.get('best_combo', 0)}"),
            ("Fruits Sliced",str(self._stats.get('fruits_sliced', 0))),
            ("Accuracy",     f"{self._stats.get('accuracy', 0):.0f}%"),
        ]
        if f_sub and f_sm:
            for i, (lbl, val) in enumerate(stats_rows):
                y = 190 + i * 58
                a_col = _ACCENT if "High" in lbl else (255,255,255)
                ls = f_sm.render(lbl, True, _DIM)
                vs = f_sub.render(val, True, a_col)
                ls.set_alpha(self._alpha)
                vs.set_alpha(self._alpha)
                surf.blit(ls, (SCREEN_W//2 - 220, y))
                surf.blit(vs, (SCREEN_W//2 + 220 - vs.get_width(), y))
                pygame.draw.line(surf, (50, 40, 80),
                                 (SCREEN_W//2 - 220, y + 46),
                                 (SCREEN_W//2 + 220, y + 46), 1)

        for _, b in self._buttons:
            b.draw(surf)
