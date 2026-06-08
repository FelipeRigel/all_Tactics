"""Shared weapon instance builder — behavior classes stay in each item file."""

from src.equipment.base import StatEffect, Weapon


def build_weapon(
    cls: type[Weapon],
    *,
    item_type: str,
    name: str,
    min_range: int,
    max_range: int,
    attack_kind: str,
    attack: int = 0,
    weight: int = 0,
) -> Weapon:
    weapon = cls.__new__(cls)
    weapon.item_type = item_type
    weapon.name = name
    weapon.min_range = min_range
    weapon.max_range = max_range
    weapon.attack_kind = attack_kind
    weapon.effects = StatEffect(attack=attack, weight=weight)
    return weapon
