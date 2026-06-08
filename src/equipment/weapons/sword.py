"""Sword — melee weapon, range 1."""

from src.equipment.base import Weapon
from src.equipment.weapons._builder import build_weapon


class Sword(Weapon):
    ITEM_TYPE = "sword"


def create_sword() -> Sword:
    return build_weapon(
        Sword,
        item_type=Sword.ITEM_TYPE,
        name="Sword",
        min_range=1,
        max_range=1,
        attack_kind="melee",
        attack=5,
        weight=2,
    )
