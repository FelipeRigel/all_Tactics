"""Bow — ranged weapon, range 2-3 only (cannot hit adjacent tiles)."""

from src.equipment.base import Weapon
from src.equipment.weapons._builder import build_weapon


class Bow(Weapon):
    ITEM_TYPE = "bow"


def create_bow() -> Bow:
    return build_weapon(
        Bow,
        item_type=Bow.ITEM_TYPE,
        name="Bow",
        min_range=2,
        max_range=3,
        attack_kind="ranged",
        attack=5,
        weight=2,
    )
