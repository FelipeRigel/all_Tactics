"""Base equipment types and stat effects."""

from abc import ABC
from dataclasses import dataclass

WEAPON_SLOT_COUNT = 3
BOOSTER_SLOT_COUNT = 4


@dataclass(frozen=True)
class StatEffect:
    """Numeric bonuses an item applies during calculations."""

    attack: int = 0
    defense: int = 0
    weight: int = 0


class Equipment(ABC):
    """Base item carried in an actor equipment slot."""

    item_type: str
    name: str
    effects: StatEffect

    def attack_bonus(self) -> int:
        return self.effects.attack

    def defense_bonus(self) -> int:
        return self.effects.defense

    def weight_bonus(self) -> int:
        return self.effects.weight


class Weapon(Equipment):
    """Weapon slot item — outgoing damage and valid attack distances."""

    min_range: int
    max_range: int
    attack_kind: str  # "melee" or "ranged"

    def is_melee(self) -> bool:
        return self.attack_kind == "melee"

    def is_ranged(self) -> bool:
        return self.attack_kind == "ranged"

    def weapon_damage(self) -> int:
        return self.effects.attack

    def is_in_range(self, distance: int) -> bool:
        return self.min_range <= distance <= self.max_range

    def range_label(self) -> str:
        if self.min_range == self.max_range:
            return str(self.min_range)
        return f"{self.min_range}-{self.max_range}"


class Armor(Equipment):
    """Body armor — physical defense."""


class Helmet(Equipment):
    """Head slot — future defense / resist."""


class Boots(Equipment):
    """Feet slot — future movement / evasion."""


class Accessory(Equipment):
    """Accessory slot — future mixed bonuses."""


class Ring(Equipment):
    """Ring slot — future magic / stat bonuses."""


class Gloves(Equipment):
    """Gloves slot — future accuracy / defense."""


class Booster(Equipment):
    """Booster slot — future magic consumable gear."""
