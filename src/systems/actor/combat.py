"""Combat formulas — damage, accuracy, flee, and hit chance."""

import random
from abc import ABC


def clamp_hit_chance(value: int) -> int:
    return max(5, min(95, value))


def unarmed_damage(strength: int) -> int:
    return strength + 1


def melee_weapon_damage(strength: int, weapon_damage: int) -> int:
    """STR/10 * weapon damage (integer math)."""
    return max(1, strength * weapon_damage // 10)


def ranged_weapon_damage(dexterity: int, weapon_damage: int) -> int:
    """DEX/10 * weapon damage (integer math)."""
    return max(1, dexterity * weapon_damage // 10)


def melee_accuracy(strength: int, dexterity: int) -> int:
    return 80 + dexterity + strength // 2


def ranged_accuracy(dexterity: int) -> int:
    return 50 + 2 * dexterity


def melee_flee(dexterity: int, speed: int) -> int:
    return 5 + dexterity + speed


def hit_chance(accuracy: int, flee: int) -> int:
    return clamp_hit_chance(accuracy - flee)


def roll_hits(hit_percent: int) -> bool:
    return random.randint(1, 100) <= hit_percent


class CombatCapabilities(ABC):
    """Marker mixin — combat logic lives on Unit in units/base.py."""

    hp: int
    max_hp: int
    party_id: int
    name: str
