# All Tactics

A simple grid-based tactics game built with Python and pygame.

## Project layout

```
all-tactics/
├── main.py                 # Entry point
├── requirements.txt        # Python dependencies
├── src/
│   ├── settings.py         # Constants (grid size, colors, FPS)
│   ├── game.py             # Main loop, event handling
│   ├── entities/
│   │   └── unit.py         # Unit data (HP, position, team)
│   ├── systems/
│   │   ├── grid.py         # Tile grid and coordinate helpers
│   │   ├── turn_manager.py # Player/enemy turn phases
│   │   └── combat.py       # Attack and damage logic
│   └── rendering/
│       └── renderer.py     # Draw grid, units, UI
```

## Setup

Python 3.12+ is required. If `python` is not found, install from [python.org](https://www.python.org/downloads/) and enable **Add to PATH**.

```powershell
cd C:\Users\felip\Projects\all-tactics
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Verify installation (hello world)

```powershell
.venv\Scripts\activate
python hello_world.py
```

You should see a window saying **Hello, All Tactics!** Press ESC or close the window to exit.

## Run the game

```powershell
python main.py
```

You should see an 8×8 grid window. Next steps: place units, click-to-move, and basic combat.
