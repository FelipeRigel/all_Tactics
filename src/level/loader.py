"""Load level configuration — map + scenario spawns."""

from dataclasses import dataclass
from pathlib import Path

from src.data.parties_db import PartyRosterEntry, load_parties_db
from src.data.parser import load_text_db
from src.maps.loader import load_map
from src.maps.map_data import MapData
from src.scene.scene import Scene
from src.units.factory import spawn_from_roster

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
LEVELS_DIR = DATA_DIR / "levels"


@dataclass(frozen=True)
class SpawnDefinition:
    roster_id: str
    col: int
    row: int


@dataclass(frozen=True)
class LevelData:
    level_id: str
    name: str
    map_id: str
    map_data: MapData
    spawns: list[SpawnDefinition]


def load_level_data(level_id: str) -> LevelData:
    path = LEVELS_DIR / f"{level_id}.txt"
    if not path.exists():
        raise FileNotFoundError(f"Level not found: {path}")

    root, sections = load_text_db(path)
    map_id = str(root["map"])

    spawns: list[SpawnDefinition] = []
    for spawn_data in sections.get("spawn", []):
        spawns.append(
            SpawnDefinition(
                roster_id=str(spawn_data["party_db"]),
                col=int(spawn_data["col"]),
                row=int(spawn_data["row"]),
            )
        )

    return LevelData(
        level_id=str(root.get("id", level_id)),
        name=str(root.get("name", level_id)),
        map_id=map_id,
        map_data=load_map(map_id),
        spawns=spawns,
    )


def build_scene(level_id: str) -> Scene:
    level = load_level_data(level_id)
    parties_db = load_parties_db()
    actors = []

    for spawn in level.spawns:
        try:
            roster = parties_db[spawn.roster_id]
        except KeyError as exc:
            raise ValueError(
                f"Roster '{spawn.roster_id}' not found in parties database."
            ) from exc

        actors.append(spawn_from_roster(roster, spawn.col, spawn.row))

    return Scene(
        level_id=level.level_id,
        level_name=level.name,
        map_data=level.map_data,
        roster_entries=_roster_entries_for_scene(parties_db, level.spawns),
        actors=actors,
    )


def _roster_entries_for_scene(
    parties_db: dict[str, PartyRosterEntry],
    spawns: list[SpawnDefinition],
) -> dict[str, PartyRosterEntry]:
    used = {spawn.roster_id for spawn in spawns}
    return {roster_id: parties_db[roster_id] for roster_id in used if roster_id in parties_db}
