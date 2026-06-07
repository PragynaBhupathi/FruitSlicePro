# 🍉 Fruit Slice Pro

A professional-grade **Fruit Ninja** clone built in Python with Pygame.  
Slice fruit, dodge bombs, chain combos, and climb the leaderboard.

---

## ✨ Features

| Category | Details |
|---|---|
| **Gameplay** | 8 fruit types, bombs, physics arcs, gravity |
| **Slicing** | Mouse-drag slicing with glowing trail & hit detection |
| **Combos** | Multi-slice combos with multiplier bonuses & animations |
| **Particles** | Juice bursts, sparks, explosions, floating score text |
| **Levels** | 9 progressive difficulty levels — faster spawns, more bombs |
| **Lives** | 3 lives (lost on misses or bomb slices) |
| **Audio** | Procedurally generated SFX & looping background music |
| **Achievements** | 11 unlockable achievements with slide-in notifications |
| **Persistence** | High scores, settings, achievements saved as JSON |
| **Visuals** | Gradient background, star field, screen shake, fade transitions |
| **Settings** | Music/SFX volume, FPS counter, fullscreen toggle |

---

## 🚀 Installation

### Requirements
- Python 3.11+
- pip

### Steps

```bash
# 1 — Clone / download the project
cd FruitSlicePro

# 2 — (Recommended) create a virtual environment
python -m venv venv
source venv/bin/activate      # macOS / Linux
venv\Scripts\activate.bat     # Windows

# 3 — Install dependencies
pip install -r requirements.txt

# 4 — Run the game
python main.py
```

---

## 🎮 Controls

| Input | Action |
|---|---|
| **Click & drag** mouse | Slice fruits / bombs |
| **ESC** | Return to main menu |
| **M** | Toggle mute |

---

## 🗂 Project Structure

```
FruitSlicePro/
├── main.py            # Entry point & scene orchestrator
├── game.py            # Core gameplay session
├── settings.py        # All constants & configuration
├── requirements.txt
├── README.md
├── src/
│   ├── fruit.py       # Fruit & Bomb objects (procedural art)
│   ├── particles.py   # Particle system & popups
│   ├── effects.py     # Trail, screen shake, background, transitions
│   ├── ui.py          # In-game HUD
│   ├── menu.py        # All menu screens
│   ├── audio.py       # Procedural audio (no external files)
│   ├── save_manager.py# JSON persistence
│   └── achievements.py# Achievement definitions & manager
└── data/
    ├── settings.json
    ├── highscores.json
    └── achievements.json
```

---

## 🏆 Achievements

| Achievement | Condition |
|---|---|
| First Blood | Slice your first fruit |
| Getting Warmed Up | Slice 10 fruits |
| Fruit Destroyer | Slice 100 fruits |
| Unstoppable | Slice 500 fruits |
| Combo King | 5× combo |
| Combo Master | 10× combo |
| High Roller | Score 500 points |
| Thousand Club | Score 1000 points |
| Bomb Survivor | Finish a game with a bomb on screen |
| Veteran | Reach Level 5 |
| Untouchable | Keep 3 lives to Level 3 |

---

## ⚙️ Architecture Notes

- **OOP** — each game object (Fruit, Bomb, Particle, Screen) is its own class.
- **No external assets** — all graphics drawn procedurally with `pygame.draw`, all audio synthesised with `numpy`.
- **Scene management** — `App` in `main.py` owns a state machine (`Scene` enum) with smooth fade transitions between screens.
- **Persistence** — `save_manager.py` handles corrupt/missing files gracefully.
- **60 FPS** — particle lists pruned each frame; collision detection uses segment-circle distance (O(n) per fruit).

---

## 🛠 Dependencies

```
pygame>=2.5.0
numpy>=1.24.0
```

No internet connection required after install.

---

*Built with ♥ and Python.*
