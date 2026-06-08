"""Build actor stats from a race baseline plus optional overrides."""

from src.units.races.base import compute_max_hp, compute_mp
from src.units.races.registry import get_race
from src.units.stats import ActorStats

STAT_OVERRIDE_KEYS = (
    "strength",
    "intelligence",
    "wisdom",
    "constitution",
    "dexterity",
    "spd",
    "weight",
    "mv",
)


def build_stats_from_race(race_id: str, overrides: dict[str, int] | None = None) -> ActorStats:
    """Start from race defaults, apply roster overrides, then derive HP and MP."""
    profile = get_race(race_id)
    kwargs = profile.attribute_kwargs()

    for key, value in (overrides or {}).items():
        if key in {"hp", "max_hp", "mp"}:
            raise ValueError(
                f"Cannot override '{key}' in roster — HP and MP are derived from race base + stats."
            )
        if key not in STAT_OVERRIDE_KEYS:
            raise ValueError(f"Unknown stat override '{key}'.")
        kwargs[key] = value

    max_hp = compute_max_hp(profile.base_hp, int(kwargs["constitution"]))
    mp = compute_mp(
        profile.base_mp,
        int(kwargs["intelligence"]),
        int(kwargs["wisdom"]),
    )

    return ActorStats.create(
        race=str(kwargs["race"]),
        hp=max_hp,
        max_hp=max_hp,
        mp=mp,
        strength=int(kwargs["strength"]),
        intelligence=int(kwargs["intelligence"]),
        wisdom=int(kwargs["wisdom"]),
        constitution=int(kwargs["constitution"]),
        dexterity=int(kwargs["dexterity"]),
        spd=int(kwargs["spd"]),
        weight=int(kwargs["weight"]),
        mv=int(kwargs["mv"]),
    )
