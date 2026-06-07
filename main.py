"""
main.py - Fruit Slice Pro entry point and scene orchestrator.
"""

from __future__ import annotations
import sys, os, logging
import pygame

# ── ensure src is importable ───────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from settings import (
    SCREEN_W, SCREEN_H, FPS, TITLE,
    SETTINGS_FILE, HIGHSCORE_FILE, ACHIEVEMENT_FILE,
)
from src.save_manager  import (
    load_settings, save_settings,
    load_highscores, save_highscores,
    load_achievements, save_achievements,
)
from src.audio         import AudioManager
from src.effects       import (
    draw_gradient_background, StarField, FadeTransition,
)
from src.achievements  import AchievementManager
from src.menu          import (
    MainMenu, HighScoreScreen, SettingsScreen, GameOverScreen,
)
from game import GameSession

logging.basicConfig(level=logging.INFO,
                    format="%(levelname)s: %(message)s")
log = logging.getLogger(__name__)


# ── Scene enum ─────────────────────────────────────────────────────────────
class Scene:
    MENU      = "menu"
    PLAY      = "play"
    SCORES    = "scores"
    SETTINGS  = "settings"
    GAME_OVER = "game_over"


class App:
    """Top-level application: owns the window, orchestrates scenes."""

    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(TITLE)

        # load persisted data
        self._settings    = load_settings(SETTINGS_FILE)
        self._highscores  = load_highscores(HIGHSCORE_FILE)
        self._ach_data    = load_achievements(ACHIEVEMENT_FILE)

        # display
        flags = pygame.FULLSCREEN if self._settings.get("fullscreen") else 0
        self._screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), flags)
        self._clock  = pygame.time.Clock()
        self._fps    = FPS

        # fonts
        self._fonts = self._load_fonts()

        # sub-systems
        self._audio  = AudioManager()
        self._audio.set_music_vol(self._settings.get("music_vol", 0.5))
        self._audio.set_sfx_vol(self._settings.get("sfx_vol",  0.7))

        self._stars  = StarField()
        self._fade   = FadeTransition()

        # achievement manager (save callback)
        self._ach_mgr = AchievementManager(
            self._ach_data,
            self._fonts["small"],
            self._fonts["btn"],
            on_unlock=lambda _: save_achievements(ACHIEVEMENT_FILE, self._ach_data),
        )

        # scene management
        self._scene: str  = Scene.MENU
        self._next_scene: str | None = None
        self._session: GameSession | None = None
        self._menu:    MainMenu | None = None
        self._go_screen: GameOverScreen | None = None

        self._build_menu()

    # ── Font loading ───────────────────────────────────────────────────────

    def _load_fonts(self) -> dict:
        """Load system fonts with nice fallbacks."""
        def f(size: int, bold: bool = False) -> pygame.font.Font:
            for name in ["Segoe UI", "Arial Rounded MT Bold", "DejaVu Sans",
                         "Ubuntu", "Liberation Sans", None]:
                try:
                    return pygame.font.SysFont(name, size, bold=bold)
                except Exception:
                    pass
            return pygame.font.Font(None, size)

        return {
            "title":       f(72, bold=True),
            "subtitle":    f(36),
            "btn":         f(28, bold=True),
            "score":       f(52, bold=True),
            "level":       f(30, bold=True),
            "combo_popup": f(40, bold=True),
            "popup":       f(26, bold=True),
            "small":       f(20),
        }

    # ── Scene builders ─────────────────────────────────────────────────────

    def _build_menu(self) -> None:
        self._menu = MainMenu(
            self._fonts,
            on_start    = lambda: self._switch(Scene.PLAY),
            on_scores   = lambda: self._switch(Scene.SCORES),
            on_settings = lambda: self._switch(Scene.SETTINGS),
            on_exit     = self._quit,
        )

    def _build_session(self) -> None:
        self._session = GameSession(
            self._fonts, self._audio,
            self._ach_mgr, self._highscores,
        )
        self._audio.start_bg()

    def _build_game_over(self) -> None:
        stats = self._session.get_stats() if self._session else {}
        save_highscores(HIGHSCORE_FILE, self._highscores)
        self._go_screen = GameOverScreen(
            self._fonts, stats,
            on_restart = lambda: self._switch(Scene.PLAY),
            on_menu    = lambda: self._switch(Scene.MENU),
            on_exit    = self._quit,
        )

    # ── Scene switching ────────────────────────────────────────────────────

    def _switch(self, target: str) -> None:
        """Begin fade-out; on completion, switch to target."""
        self._next_scene = target
        self._fade.fade_out(speed=10)
        self._audio.play_sfx("button")

    def _complete_switch(self) -> None:
        scene = self._next_scene
        self._next_scene = None

        if scene == Scene.MENU:
            self._build_menu()
            self._audio.stop_bg()
        elif scene == Scene.PLAY:
            self._build_session()
        elif scene == Scene.GAME_OVER:
            self._build_game_over()

        self._scene = scene
        self._fade.fade_in(speed=10)

    # ── Main loop ──────────────────────────────────────────────────────────

    def run(self) -> None:
        self._fade.fade_in(speed=8)

        while True:
            dt_ms = self._clock.tick(FPS)
            real_fps = int(self._clock.get_fps())

            # ── events ────────────────────────────────────────────────────
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    self._quit()
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_ESCAPE:
                        if self._scene == Scene.PLAY:
                            self._switch(Scene.MENU)
                        else:
                            self._quit()
                    if ev.key == pygame.K_m:
                        self._audio.toggle_mute()

                # route events to active scene
                if self._scene == Scene.MENU and self._menu:
                    self._menu.handle_event(ev)
                elif self._scene == Scene.PLAY and self._session:
                    self._session.handle_event(ev)
                elif self._scene == Scene.GAME_OVER and self._go_screen:
                    self._go_screen.handle_event(ev)
                elif self._scene == Scene.SCORES:
                    if not hasattr(self, "_scores_screen"):
                        self._scores_screen = HighScoreScreen(
                            self._fonts, self._highscores,
                            on_back=lambda: self._switch(Scene.MENU))
                    self._scores_screen.handle_event(
                        ev, on_back=lambda: self._switch(Scene.MENU))
                elif self._scene == Scene.SETTINGS:
                    if not hasattr(self, "_settings_screen"):
                        self._settings_screen = SettingsScreen(
                            self._fonts, self._settings,
                            on_back=lambda: self._switch(Scene.MENU),
                            on_change=self._on_settings_change)
                    self._settings_screen.handle_event(ev)

            # ── update ────────────────────────────────────────────────────
            self._stars.update()
            self._fade.update()

            if self._fade.done and self._next_scene:
                self._complete_switch()

            if self._scene == Scene.MENU and self._menu:
                self._menu.update()
            elif self._scene == Scene.PLAY and self._session:
                self._session.update(dt_ms)
                if self._session.game_over and not self._next_scene:
                    self._switch(Scene.GAME_OVER)
            elif self._scene == Scene.GAME_OVER and self._go_screen:
                self._go_screen.update()
            elif self._scene == Scene.SCORES and hasattr(self, "_scores_screen"):
                self._scores_screen.update()
            elif self._scene == Scene.SETTINGS and hasattr(self, "_settings_screen"):
                self._settings_screen.update()

            # ── draw ──────────────────────────────────────────────────────
            draw_gradient_background(self._screen)
            self._stars.draw(self._screen)

            if self._scene == Scene.MENU and self._menu:
                self._menu.draw(self._screen)
            elif self._scene == Scene.PLAY and self._session:
                self._session.draw(
                    self._screen,
                    self._settings.get("show_fps", False),
                    real_fps,
                )
            elif self._scene == Scene.GAME_OVER and self._go_screen:
                self._go_screen.draw(self._screen)
            elif self._scene == Scene.SCORES and hasattr(self, "_scores_screen"):
                self._scores_screen.draw(self._screen)
            elif self._scene == Scene.SETTINGS and hasattr(self, "_settings_screen"):
                self._settings_screen.draw(self._screen)

            self._fade.draw(self._screen)
            pygame.display.flip()

    # ── Callbacks ──────────────────────────────────────────────────────────

    def _on_settings_change(self, settings: dict) -> None:
        self._audio.set_music_vol(settings.get("music_vol", 0.5))
        self._audio.set_sfx_vol(settings.get("sfx_vol", 0.7))
        save_settings(SETTINGS_FILE, settings)

        # apply fullscreen toggle
        flags = pygame.FULLSCREEN if settings.get("fullscreen") else 0
        self._screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), flags)

    def _quit(self) -> None:
        save_settings(SETTINGS_FILE, self._settings)
        save_highscores(HIGHSCORE_FILE, self._highscores)
        pygame.quit()
        sys.exit()


# ── Entry point ────────────────────────────────────────────────────────────

if __name__ == "__main__":
    App().run()
