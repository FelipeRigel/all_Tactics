"""Spawn runtime unit instances from templates and roster data."""

from src.data.parties_db import PartyRosterEntry
from src.equipment.registry import create_armor, create_weapon
from src.units.base import Unit
from src.units.grunt import Grunt
from src.units.knight import Knight
from src.units.races.build import build_stats_from_race
from src.units.stats import ActorStats

UNIT_TEMPLATES: dict[str, type[Unit]] = {
    Knight.UNIT_TYPE: Knight,
    Grunt.UNIT_TYPE: Grunt,
}


def _equip_weapons(unit: Unit, weapons: tuple[str | None, ...]) -> None:
    for slot, weapon_id in enumerate(weapons):
        if weapon_id:
            unit.equipment.equip_weapon(create_weapon(weapon_id), slot=slot)


def spawn_unit(
    unit_type: str,
    *,
    party_id: int,
    col: int,
    row: int,
    stats: ActorStats,
    display_name: str,
    weapons: tuple[str | None, ...] = (),
    armor: str | None = None,
) -> Unit:
    try:
        template = UNIT_TEMPLATES[unit_type]
    except KeyError as exc:
        known = ", ".join(sorted(UNIT_TEMPLATES))
        raise ValueError(f"Unknown unit template '{unit_type}'. Known: {known}.") from exc

    unit = template(
        party_id=party_id,
        col=col,
        row=row,
        stats=stats,
        display_name=display_name,
    )

    _equip_weapons(unit, weapons)
    if armor:
        unit.equipment.equip_armor(create_armor(armor))

    return unit


def spawn_from_roster(entry: PartyRosterEntry, col: int, row: int) -> Unit:
    stats = build_stats_from_race(entry.race, entry.stat_overrides)
    return spawn_unit(
        entry.unit_type,
        party_id=entry.party_id,
        col=col,
        row=row,
        stats=stats,
        display_name=entry.display_name,
        weapons=entry.weapons,
        armor=entry.armor,
    )
