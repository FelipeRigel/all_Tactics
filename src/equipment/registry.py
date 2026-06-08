"""Factory for creating equipment by type id."""

from src.equipment.armor.hide import create_hide_armor
from src.equipment.armor.plate import create_plate_armor
from src.equipment.base import Armor, Weapon
from src.equipment.weapons.bow import create_bow
from src.equipment.weapons.club import create_club
from src.equipment.weapons.lance import create_lance
from src.equipment.weapons.sword import create_sword

WEAPON_FACTORIES: dict[str, callable] = {
    "sword": create_sword,
    "club": create_club,
    "bow": create_bow,
    "lance": create_lance,
}

ARMOR_FACTORIES: dict[str, callable] = {
    "plate_armor": create_plate_armor,
    "hide_armor": create_hide_armor,
}


def create_weapon(item_type: str) -> Weapon:
    try:
        factory = WEAPON_FACTORIES[item_type]
    except KeyError as exc:
        known = ", ".join(sorted(WEAPON_FACTORIES))
        raise ValueError(f"Unknown weapon '{item_type}'. Known: {known}.") from exc
    return factory()


def create_armor(item_type: str) -> Armor:
    try:
        factory = ARMOR_FACTORIES[item_type]
    except KeyError as exc:
        known = ", ".join(sorted(ARMOR_FACTORIES))
        raise ValueError(f"Unknown armor '{item_type}'. Known: {known}.") from exc
    return factory()
