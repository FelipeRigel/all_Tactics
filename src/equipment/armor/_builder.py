"""Shared armor instance builder."""

from src.equipment.base import Armor, StatEffect


def build_armor(
    cls: type[Armor],
    *,
    item_type: str,
    name: str,
    defense: int = 0,
    weight: int = 0,
) -> Armor:
    armor = cls.__new__(cls)
    armor.item_type = item_type
    armor.name = name
    armor.effects = StatEffect(defense=defense, weight=weight)
    return armor
