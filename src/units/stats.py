from __future__ import annotations

"""
Actor stat model for All Tactics.

Two stat wrappers:

- ``InfoStat`` — informational only. Shown in UI/docs; not read by gameplay systems yet.
- ``SetStat``  — gameplay stat (name suffix *Set*). Reserved for systems that will
  drive combat, movement, turns, sprites, or race abilities.

Stat reference
--------------

race_set (SetStat[str])
    Race id (e.g. human, orc). Defaults from :mod:`src.units.races`; roster may override stats.

hp (SetStat[int])
    Health Points. Current life. Unit is defeated at 0.
    Derived: race base HP + ceil(CON / 2).

max_hp (SetStat[int])
    Maximum Health Points. Same formula as current HP at spawn.

mp (InfoStat[int])
    Magic Points. Future: fuels spells and special skills.
    Derived: race base MP + INT + ceil(WIS / 2).

strength (InfoStat[int]) — STR
    Physical power. Future: melee damage and carry limits.

intelligence (InfoStat[int]) — INT
    Magic power. Future: spell damage and MP growth.

wisdom (InfoStat[int]) — WIS
    Force of will. Future: magical defense and chance to resist debuffs.

constitution (InfoStat[int]) — CON
    Constitution. Future: physical defense and HP growth.

dexterity (InfoStat[int]) — DEX
    Accuracy. Future: hit chance and evasion.

spd (SetStat[int]) — SPD
    Speed. Turn order in the queue; future: extra actions per turn.

weight_set (SetStat[int])
    Weight. Future: movement cost and speed penalties.

mv (SetStat[int]) — MV
    Mobility. Tile distance the actor can travel per move action.
"""

from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass
class InfoStat:
    """Informational stat — documented and displayed, not wired to systems yet."""

    value: int


@dataclass
class SetStat(Generic[T]):
    """Gameplay stat — will be consumed by actor or environment systems."""

    value: T


@dataclass
class ActorStats:
    """Full stat block for a battlefield actor."""

    # --- Set stats (gameplay-active or planned) ---
    race_set: SetStat[str]
    hp: SetStat[int]
    max_hp: SetStat[int]
    spd: SetStat[int]
    weight_set: SetStat[int]
    mv: SetStat[int]

    # --- Info stats (documentation / UI for now) ---
    mp: InfoStat
    strength: InfoStat
    intelligence: InfoStat
    wisdom: InfoStat
    constitution: InfoStat
    dexterity: InfoStat

    @classmethod
    def create(
        cls,
        *,
        race: str = "human",
        hp: int = 10,
        max_hp: int | None = None,
        mp: int = 0,
        strength: int = 10,
        intelligence: int = 10,
        wisdom: int = 10,
        constitution: int = 10,
        dexterity: int = 10,
        spd: int = 5,
        weight: int = 10,
        mv: int = 3,
    ) -> ActorStats:
        resolved_max_hp = max_hp if max_hp is not None else hp
        return cls(
            race_set=SetStat(race),
            hp=SetStat(hp),
            max_hp=SetStat(resolved_max_hp),
            spd=SetStat(spd),
            weight_set=SetStat(weight),
            mv=SetStat(mv),
            mp=InfoStat(mp),
            strength=InfoStat(strength),
            intelligence=InfoStat(intelligence),
            wisdom=InfoStat(wisdom),
            constitution=InfoStat(constitution),
            dexterity=InfoStat(dexterity),
        )

    def display_lines(self) -> list[str]:
        """UI lines mirroring the stat reference in this module's docstring."""
        return [
            f"Race [Set]: {self.race_set.value}",
            f"HP [Set]: {self.hp.value}/{self.max_hp.value}",
            f"MP: {self.mp.value}",
            f"STR: {self.strength.value}",
            f"INT: {self.intelligence.value}",
            f"WIS: {self.wisdom.value}",
            f"CON: {self.constitution.value}",
            f"DEX: {self.dexterity.value}",
            f"SPD [Set]: {self.spd.value}",
            f"Weight [Set]: {self.weight_set.value}",
            f"MV [Set]: {self.mv.value}",
        ]
