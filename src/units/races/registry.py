"""Lookup race profiles by id."""

from src.units.races.base import RaceProfile
from src.units.races.human import HUMAN
from src.units.races.orc import ORC

RACES: dict[str, RaceProfile] = {
    HUMAN.race_id: HUMAN,
    ORC.race_id: ORC,
}


def get_race(race_id: str) -> RaceProfile:
    try:
        return RACES[race_id]
    except KeyError as exc:
        known = ", ".join(sorted(RACES))
        raise ValueError(f"Unknown race '{race_id}'. Known: {known}.") from exc
