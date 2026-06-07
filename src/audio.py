"""
audio.py - Audio manager using pygame.sndarray for procedurally generated sounds.
No external audio files required.
"""

from __future__ import annotations
import math, logging, numpy as np
import pygame
from settings import DEFAULT_MUSIC_VOL, DEFAULT_SFX_VOL

log = logging.getLogger(__name__)

SAMPLE_RATE = 44100


def _make_array(samples: np.ndarray) -> pygame.sndarray.make_sound:
    """Convert mono float32 array (−1..1) to a pygame Sound."""
    s = np.clip(samples, -1.0, 1.0)
    stereo = np.column_stack([s, s])
    pcm = (stereo * 32767).astype(np.int16)
    return pygame.sndarray.make_sound(pcm)


def _sine(freq: float, duration: float, vol: float = 1.0,
          attack: float = 0.01, decay: float = 0.1) -> np.ndarray:
    n = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, n, endpoint=False)
    wave = np.sin(2 * np.pi * freq * t) * vol
    env = np.ones(n)
    a = int(SAMPLE_RATE * attack)
    d = int(SAMPLE_RATE * decay)
    if a: env[:a] = np.linspace(0, 1, a)
    if d: env[-d:] = np.linspace(1, 0, d)
    return wave * env


def _noise(duration: float, vol: float = 1.0, decay: float = 0.05) -> np.ndarray:
    n = int(SAMPLE_RATE * duration)
    wave = (np.random.random(n) * 2 - 1) * vol
    d = int(SAMPLE_RATE * decay)
    if d: wave[-d:] *= np.linspace(1, 0, d)
    return wave


def _build_slice() -> pygame.mixer.Sound:
    """Swish / whoosh sound."""
    n = int(SAMPLE_RATE * 0.18)
    t = np.linspace(0, 0.18, n)
    freq = np.linspace(800, 200, n)
    wave = np.sin(2 * np.pi * np.cumsum(freq) / SAMPLE_RATE)
    env = np.exp(-t * 18)
    noise = (np.random.random(n) * 2 - 1) * 0.3
    return _make_array((wave * 0.6 + noise) * env)


def _build_combo() -> pygame.mixer.Sound:
    freqs = [523, 659, 784, 1047]
    chunks = []
    for f in freqs:
        chunks.append(_sine(f, 0.08, 0.8, attack=0.005, decay=0.04))
    wave = np.concatenate(chunks)
    return _make_array(wave)


def _build_explosion() -> pygame.mixer.Sound:
    n = int(SAMPLE_RATE * 0.4)
    noise = _noise(0.4, 0.9, decay=0.2)
    t = np.linspace(0, 0.4, n)
    boom = np.sin(2 * np.pi * 60 * t) * np.exp(-t * 8)
    return _make_array(noise * 0.6 + boom * 0.4)


def _build_button() -> pygame.mixer.Sound:
    return _make_array(_sine(880, 0.06, 0.5, attack=0.005, decay=0.04))


def _build_game_over() -> pygame.mixer.Sound:
    freqs = [440, 370, 330, 220]
    chunks = []
    for f in freqs:
        chunks.append(_sine(f, 0.15, 0.7, attack=0.01, decay=0.08))
    return _make_array(np.concatenate(chunks))


def _build_level_up() -> pygame.mixer.Sound:
    freqs = [523, 659, 784, 880, 1047]
    chunks = [_sine(f, 0.07, 0.7, attack=0.005, decay=0.03) for f in freqs]
    return _make_array(np.concatenate(chunks))


def _build_miss() -> pygame.mixer.Sound:
    return _make_array(_sine(220, 0.12, 0.6, attack=0.005, decay=0.08))


def _build_bg_music() -> pygame.mixer.Sound:
    """Simple loopable background tone cluster."""
    dur = 4.0
    n = int(SAMPLE_RATE * dur)
    t = np.linspace(0, dur, n)
    wave  = np.sin(2 * np.pi * 110 * t) * 0.15
    wave += np.sin(2 * np.pi * 138 * t) * 0.10
    wave += np.sin(2 * np.pi * 165 * t) * 0.08
    wave += np.sin(2 * np.pi * 220 * t) * 0.06
    # gentle LFO tremolo
    lfo = 0.8 + 0.2 * np.sin(2 * np.pi * 0.5 * t)
    return _make_array(wave * lfo)


class AudioManager:
    """Manages all game audio with volume control and mute."""

    def __init__(self) -> None:
        self.music_vol: float  = DEFAULT_MUSIC_VOL
        self.sfx_vol:   float  = DEFAULT_SFX_VOL
        self._muted:    bool   = False
        self._sounds:   dict   = {}
        self._bg_channel: pygame.mixer.Channel | None = None
        self._ready = False
        self._init()

    def _init(self) -> None:
        try:
            pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2, buffer=512)
            self._sounds = {
                "slice":     _build_slice(),
                "combo":     _build_combo(),
                "explosion": _build_explosion(),
                "button":    _build_button(),
                "game_over": _build_game_over(),
                "level_up":  _build_level_up(),
                "miss":      _build_miss(),
                "bg":        _build_bg_music(),
            }
            self._ready = True
            log.info("AudioManager ready.")
        except Exception as e:
            log.warning("Audio init failed: %s", e)

    # ── volume ─────────────────────────────────────────────────────────────

    def set_music_vol(self, v: float) -> None:
        self.music_vol = max(0.0, min(1.0, v))
        if self._bg_channel and self._bg_channel.get_busy():
            self._bg_channel.set_volume(self.music_vol if not self._muted else 0.0)

    def set_sfx_vol(self, v: float) -> None:
        self.sfx_vol = max(0.0, min(1.0, v))

    def toggle_mute(self) -> None:
        self._muted = not self._muted
        self.set_music_vol(self.music_vol)

    # ── playback ───────────────────────────────────────────────────────────

    def play_sfx(self, name: str) -> None:
        if not self._ready or self._muted:
            return
        snd = self._sounds.get(name)
        if snd:
            snd.set_volume(self.sfx_vol)
            snd.play()

    def start_bg(self) -> None:
        if not self._ready:
            return
        bg = self._sounds.get("bg")
        if bg:
            bg.set_volume(self.music_vol if not self._muted else 0.0)
            self._bg_channel = bg.play(loops=-1)

    def stop_bg(self) -> None:
        if self._bg_channel:
            self._bg_channel.stop()
