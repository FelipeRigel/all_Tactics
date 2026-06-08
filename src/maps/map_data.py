"""Map definitions — grid dimensions and identity."""

from dataclasses import dataclass


@dataclass(frozen=True)
class MapData:
    map_id: str
    name: str
    cols: int
    rows: int
