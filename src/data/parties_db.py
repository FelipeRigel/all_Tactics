"""Party roster text database."""

from dataclasses import dataclass
from pathlib import Path

from src.data.parser import load_text_db
from src.equipment.base import WEAPON_SLOT_COUNT
from src.units.races.build import STAT_OVERRIDE_KEYS

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
PARTIES_PATH = DATA_DIR / "parties.txt"


@dataclass(frozen=True)
class PartyRosterEntry:
    roster_id: str
    party_id: int
    party_name: str
    unit_type: str
    display_name: str
    weapons: tuple[str | None, ...]
    armor: str | None
    race: str
    stat_overrides: dict[str, int]


def _parse_weapons(data: dict[str, object]) -> tuple[str | None, ...]:
    weapons: list[str | None] = []

    legacy = data.get("weapon")
    if legacy:
        weapons.append(str(legacy))

    for slot in range(1, WEAPON_SLOT_COUNT + 1):
        key = f"weapon_{slot}"
        if key in data:
            value = data[key]
            weapons.append(str(value) if value else None)

    if not weapons and legacy is None:
        return tuple(None for _ in range(WEAPON_SLOT_COUNT))

    padded = (weapons + [None] * WEAPON_SLOT_COUNT)[:WEAPON_SLOT_COUNT]
    return tuple(padded)


def _parse_stat_overrides(data: dict[str, object]) -> dict[str, int]:
    overrides: dict[str, int] = {}
    for key in STAT_OVERRIDE_KEYS:
        if key in data:
            overrides[key] = int(data[key])
    return overrides


def _entry_from_section(roster_id: str, data: dict[str, object]) -> PartyRosterEntry:
    if "race" not in data:
        raise ValueError(f"[{roster_id}] missing required field 'race'.")

    return PartyRosterEntry(
        roster_id=roster_id,
        party_id=int(data["party_id"]),
        party_name=str(data["party_name"]),
        unit_type=str(data["unit_type"]),
        display_name=str(data["display_name"]),
        weapons=_parse_weapons(data),
        armor=str(data["armor"]) if data.get("armor") else None,
        race=str(data["race"]),
        stat_overrides=_parse_stat_overrides(data),
    )


def load_parties_db(path: Path = PARTIES_PATH) -> dict[str, PartyRosterEntry]:
    _root, sections = load_text_db(path)
    entries: dict[str, PartyRosterEntry] = {}

    for section_id, section_list in sections.items():
        if not section_list:
            continue
        entries[section_id] = _entry_from_section(section_id, section_list[0])

    return entries
