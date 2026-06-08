"""Runtime battlefield scene — map + actor instances on the grid."""

from dataclasses import dataclass

from src.data.parties_db import PartyRosterEntry
from src.entities.party import Party
from src.maps.map_data import MapData
from src.rendering.panels import tile_stat_lines
from src.systems.env.battlefield import unit_at
from src.systems.env.grid import Grid
from src.units.base import Unit


@dataclass
class Scene:
    """All scenario state: map layout and placed actors."""

    level_id: str
    level_name: str
    map_data: MapData
    roster_entries: dict[str, PartyRosterEntry]
    actors: list[Unit]
    grid: Grid | None = None

    def __post_init__(self) -> None:
        if self.grid is None:
            self.grid = Grid(self.map_data.cols, self.map_data.rows)

    @property
    def parties(self) -> list[Party]:
        seen: dict[int, Party] = {}
        for entry in self.roster_entries.values():
            if entry.party_id not in seen:
                seen[entry.party_id] = Party(id=entry.party_id, name=entry.party_name)
        return list(seen.values())

    def party_name(self, party_id: int) -> str:
        for party in self.parties:
            if party.id == party_id:
                return party.name
        return f"Party {party_id}"

    def tile_info_at(self, col: int, row: int) -> list[str]:
        unit = unit_at(self.actors, col, row)
        party_name = self.party_name(unit.party_id) if unit else None
        return tile_stat_lines(col, row, unit, party_name)
