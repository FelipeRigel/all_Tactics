"""Load map data from text files."""

from pathlib import Path

from src.data.parser import load_text_db
from src.maps.map_data import MapData

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
MAPS_DIR = DATA_DIR / "maps"


def load_map(map_id: str) -> MapData:
    path = MAPS_DIR / f"{map_id}.txt"
    if not path.exists():
        raise FileNotFoundError(f"Map not found: {path}")

    root, _sections = load_text_db(path)

    return MapData(
        map_id=str(root.get("id", map_id)),
        name=str(root.get("name", map_id)),
        cols=int(root["cols"]),
        rows=int(root["rows"]),
    )
