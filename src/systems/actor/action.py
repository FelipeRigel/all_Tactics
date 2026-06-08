"""Action targeting helpers and action modes."""

from abc import ABC
from enum import Enum, auto

from src.systems.actor.movement import get_reachable_tiles
from src.systems.env.battlefield import unit_at
from src.systems.env.grid import Grid


class ActionMode(Enum):
    NONE = auto()
    MOVE = auto()
    ATTACK = auto()
    INTERACT = auto()


def manhattan_distance(a: tuple[int, int], b: tuple[int, int]) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class ActionCapabilities(ABC):
    """Targeting helpers — perform_* actions live on Unit in units/base.py."""

    move_range: int
    party_id: int
    col: int
    row: int
    name: str

    @property
    def position(self) -> tuple[int, int]:
        return self.col, self.row

    def get_move_targets(self, units: list, grid: Grid) -> set[tuple[int, int]]:
        return get_reachable_tiles(self, units, grid)

    def can_move_to(self, col: int, row: int, units: list, grid: Grid) -> bool:
        return (col, row) in self.get_move_targets(units, grid)

    def get_attack_targets(self, units: list) -> list:
        targets = []
        min_range = self.attack_min_range
        max_range = self.attack_max_range
        for other in units:
            if not self.can_attack(other):
                continue
            distance = manhattan_distance(self.position, other.position)
            if min_range <= distance <= max_range:
                targets.append(other)
        return targets

    def get_interact_targets(self, units: list, grid: Grid) -> set[tuple[int, int]]:
        tiles = set(grid.neighbors(self.col, self.row))
        for other in units:
            if other.is_alive() and other.position in tiles:
                tiles.add(other.position)
        return tiles

    def get_interact_dialog(self, col: int, row: int, units: list) -> str:
        target = unit_at(units, col, row)
        if target and target is not self:
            return f"{self.name} interacts with {target.name}."
        return f"{self.name} interacts with tile ({col}, {row})."
