"""
settings.py - Global game constants and configuration for Fruit Slice Pro.
"""

import os

# ── Paths ──────────────────────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR  = os.path.join(BASE_DIR, "assets")
DATA_DIR   = os.path.join(BASE_DIR, "data")
IMG_DIR    = os.path.join(ASSET_DIR, "images")
SND_DIR    = os.path.join(ASSET_DIR, "sounds")
FNT_DIR    = os.path.join(ASSET_DIR, "fonts")

SETTINGS_FILE   = os.path.join(DATA_DIR, "settings.json")
HIGHSCORE_FILE  = os.path.join(DATA_DIR, "highscores.json")
ACHIEVEMENT_FILE = os.path.join(DATA_DIR, "achievements.json")

# ── Display ────────────────────────────────────────────────────────────────
SCREEN_W   = 1280
SCREEN_H   = 720
FPS        = 60
TITLE      = "Fruit Slice Pro"

# ── Physics ────────────────────────────────────────────────────────────────
GRAVITY         = 0.30
FRUIT_SPEED_MIN = 18.0
FRUIT_SPEED_MAX = 22.0
FRUIT_ARC_MIN   = -5.0   # horizontal velocity
FRUIT_ARC_MAX   =  5.0
SPAWN_Y_OFFSET  = 60     # pixels below screen bottom

# ── Gameplay ───────────────────────────────────────────────────────────────
MAX_LIVES            = 3
MISS_PENALTY         = 1        # lives lost when fruit falls
BOMB_PENALTY         = 1
COMBO_WINDOW_MS      = 400      # ms within which slices count as combo
COMBO_BONUS_BASE     = 10

# ── Level progression ──────────────────────────────────────────────────────
LEVEL_SCORE_THRESHOLDS = [0, 100, 250, 450, 700, 1000, 1400, 1900, 2500, 9999999]
BASE_SPAWN_INTERVAL_MS = 1400   # ms between spawns at level 1
MIN_SPAWN_INTERVAL_MS  = 450
BOMB_CHANCE_BASE       = 0.08
BOMB_CHANCE_PER_LEVEL  = 0.015

# ── Trail / Slice ──────────────────────────────────────────────────────────
TRAIL_MAX_POINTS    = 22
TRAIL_THICKNESS_MAX = 8
TRAIL_LIFETIME_MS   = 180
SLICE_DETECT_DIST   = 48        # pixels — radius for hit detection

# ── Colours ────────────────────────────────────────────────────────────────
COL_BG_TOP       = (10,  8, 28)
COL_BG_BOT       = (28, 14, 52)
COL_TRAIL        = (255, 255, 255)
COL_TRAIL_GLOW   = (160, 220, 255)
COL_UI_TEXT      = (255, 255, 255)
COL_HEART_FULL   = (230,  60,  80)
COL_HEART_EMPTY  = ( 80,  40,  50)
COL_SCORE        = (255, 230,  80)
COL_COMBO        = (255, 140,  40)
COL_LEVEL        = (100, 220, 255)
COL_OVERLAY      = (  0,   0,   0, 160)

# ── Fruit catalogue ────────────────────────────────────────────────────────
# (name, score, radius, body_colour, highlight_colour, seed_colour)
FRUIT_DATA = [
    ("apple",      10, 34, (200,  40,  40), (255, 100,  80), (180, 120,  60)),
    ("orange",     12, 34, (230, 130,  20), (255, 180,  60), (200, 100,  20)),
    ("banana",     15, 28, (240, 210,  30), (255, 245, 100), (180, 140,  20)),
    ("mango",      18, 32, (255, 160,  20), (255, 210,  80), (220,  80,  20)),
    ("watermelon", 20, 42, ( 60, 180,  60), (120, 220,  80), (200,  40,  40)),
    ("pineapple",  22, 36, (220, 190,  30), (255, 230,  80), (160, 120,  20)),
    ("strawberry", 25, 26, (220,  50,  70), (255, 120, 100), (240, 220,  80)),
    ("kiwi",       30, 28, ( 80, 140,  60), (130, 190,  80), (220, 190, 140)),
]

# ── Audio defaults ─────────────────────────────────────────────────────────
DEFAULT_MUSIC_VOL  = 0.5
DEFAULT_SFX_VOL    = 0.7
