"""Per-unit turn queue ordered by speed."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.units.base import Unit


class TurnManager:
    def __init__(self, units: list[Unit]) -> None:
        self.round_number = 1
        self.queue: list[Unit] = []
        self.queue_index = 0
        self.has_moved = False
        self.has_acted = False
        self._units = units
        self.rebuild_queue()

    @property
    def current_actor(self) -> Unit | None:
        if not self.queue:
            return None
        return self.queue[self.queue_index]

    def rebuild_queue(self) -> None:
        self.queue = sorted(
            [unit for unit in self._units if unit.is_alive()],
            key=lambda unit: unit.speed,
            reverse=True,
        )
        if self.queue_index >= len(self.queue):
            self.queue_index = 0

    def ordered_queue(self) -> list[Unit]:
        if not self.queue:
            return []
        return self.queue[self.queue_index :] + self.queue[: self.queue_index]

    def begin_actor_turn(self) -> None:
        self.has_moved = False
        self.has_acted = False

    def can_move(self) -> bool:
        return not self.has_moved

    def can_act(self) -> bool:
        return not self.has_acted

    def mark_moved(self) -> None:
        self.has_moved = True

    def mark_acted(self) -> None:
        self.has_acted = True

    def end_turn(self) -> None:
        if not self.queue:
            return

        self.queue_index += 1
        if self.queue_index >= len(self.queue):
            self.round_number += 1
            self.rebuild_queue()
            self.queue_index = 0

        self.begin_actor_turn()
