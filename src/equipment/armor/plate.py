"""Plate armor."""

from src.equipment.armor._builder import build_armor
from src.equipment.base import Armor


class PlateArmor(Armor):
    ITEM_TYPE = "plate_armor"


def create_plate_armor() -> PlateArmor:
    return build_armor(
        PlateArmor,
        item_type=PlateArmor.ITEM_TYPE,
        name="Plate Armor",
        defense=3,
        weight=5,
    )
