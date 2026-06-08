"""Hide armor."""

from src.equipment.armor._builder import build_armor
from src.equipment.base import Armor


class HideArmor(Armor):
    ITEM_TYPE = "hide_armor"


def create_hide_armor() -> HideArmor:
    return build_armor(
        HideArmor,
        item_type=HideArmor.ITEM_TYPE,
        name="Hide Armor",
        defense=1,
        weight=2,
    )
