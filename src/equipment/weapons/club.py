"""Club — melee weapon, range 1."""

from src.equipment.base import Weapon
from src.equipment.weapons._builder import build_weapon


class Club(Weapon):
    ITEM_TYPE = "club"


def create_club() -> Club:
    return build_weapon(
        Club,
        item_type=Club.ITEM_TYPE,
        name="Club",
        min_range=1,
        max_range=1,
        attack_kind="melee",
        attack=4,
        weight=3,
    )
