"""Lance — melee weapon, range 1-2."""

from src.equipment.base import Weapon
from src.equipment.weapons._builder import build_weapon


class Lance(Weapon):
    ITEM_TYPE = "lance"


def create_lance() -> Lance:
    return build_weapon(
        Lance,
        item_type=Lance.ITEM_TYPE,
        name="Lance",
        min_range=1,
        max_range=2,
        attack_kind="melee",
        attack=3,
        weight=4,
    )
