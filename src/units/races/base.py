"""Race profile — default stat baselines for actor creation."""

import math
from dataclasses import dataclass


def compute_max_hp(base_hp: int, constitution: int) -> int:
    """Race base HP + CON/2, rounded up."""
    return base_hp + math.ceil(constitution / 2)


def compute_mp(base_mp: int, intelligence: int, wisdom: int) -> int:
    """Race base MP + INT + WIS/2, rounded up."""
    return base_mp + intelligence + math.ceil(wisdom / 2)


@dataclass(frozen=True)
class RaceProfile:
    """Default stats shared by all actors of a race."""

    race_id: str
    display_name: str
    base_hp: int
    base_mp: int
    strength: int = 10
    intelligence: int = 10
    wisdom: int = 10
    constitution: int = 10
    dexterity: int = 10
    spd: int = 5
    weight: int = 10
    mv: int = 3

    def attribute_kwargs(self) -> dict[str, int | str]:
        """Race defaults before roster overrides; HP/MP are derived later."""
        return {
            "race": self.race_id,
            "strength": self.strength,
            "intelligence": self.intelligence,
            "wisdom": self.wisdom,
            "constitution": self.constitution,
            "dexterity": self.dexterity,
            "spd": self.spd,
            "weight": self.weight,
            "mv": self.mv,
        }
