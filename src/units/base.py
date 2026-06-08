"""
Base unit template runtime instance.

Unit *classes* (Knight, Grunt) define behavior only.
Instances are spawned from party DB + level data via :mod:`src.units.factory`.
Position lives on the scene, not the template class.
"""

from src.equipment.slots import EquipmentSlots
from src.systems.actor.action import ActionCapabilities
from src.systems.actor.combat import (
    CombatCapabilities,
    hit_chance,
    melee_accuracy,
    melee_flee,
    melee_weapon_damage,
    ranged_accuracy,
    ranged_weapon_damage,
    roll_hits,
    unarmed_damage,
)
from src.systems.env.grid import Grid
from src.units.stats import ActorStats


class Unit(ActionCapabilities, CombatCapabilities):
    """Runtime actor instance placed on a scene."""

    UNARMED_RANGE = 1
    UNARMED_LABEL = "Unarmed"
    UNIT_TYPE = "unit"

    def __init__(
        self,
        *,
        party_id: int,
        col: int,
        row: int,
        stats: ActorStats,
        display_name: str,
    ) -> None:
        self.name = display_name
        self.unit_type = self.UNIT_TYPE
        self.party_id = party_id
        self.col = col
        self.row = row
        self.stats = stats
        self.equipment = EquipmentSlots()

    @property
    def hp(self) -> int:
        return self.stats.hp.value

    @hp.setter
    def hp(self, value: int) -> None:
        self.stats.hp.value = value

    @property
    def max_hp(self) -> int:
        return self.stats.max_hp.value

    @property
    def speed(self) -> int:
        return self.stats.spd.value

    @property
    def strength(self) -> int:
        return self.stats.strength.value

    @property
    def dexterity(self) -> int:
        return self.stats.dexterity.value

    @property
    def move_range(self) -> int:
        return self.stats.mv.value

    @property
    def attack_min_range(self) -> int:
        bounds = self.equipment.attack_range_bounds()
        if bounds:
            return bounds[0]
        return 1

    @property
    def attack_max_range(self) -> int:
        bounds = self.equipment.attack_range_bounds()
        if bounds:
            return bounds[1]
        return self.UNARMED_RANGE

    @property
    def attack_range_label(self) -> str:
        if self.attack_min_range == self.attack_max_range:
            return str(self.attack_min_range)
        return f"{self.attack_min_range}-{self.attack_max_range}"

    def effective_defense(self) -> int:
        return self.equipment.defense_bonus()

    def attack_mode_label(self) -> str:
        weapon = self.equipment.weapon_for_attack()
        if weapon:
            return weapon.name
        return self.UNARMED_LABEL

    def projected_attack_damage(self) -> int:
        weapon = self.equipment.weapon_for_attack()
        if weapon is None:
            return unarmed_damage(self.strength)
        if weapon.is_ranged():
            return ranged_weapon_damage(self.dexterity, weapon.weapon_damage())
        return melee_weapon_damage(self.strength, weapon.weapon_damage())

    def attack_accuracy(self) -> int:
        weapon = self.equipment.weapon_for_attack()
        if weapon and weapon.is_ranged():
            return ranged_accuracy(self.dexterity)
        return melee_accuracy(self.strength, self.dexterity)

    def flee_rating(self) -> int:
        return melee_flee(self.dexterity, self.speed)

    def hit_chance_against(self, target) -> int:
        return hit_chance(self.attack_accuracy(), target.flee_rating())

    def is_alive(self) -> bool:
        return self.hp > 0

    def stat_lines(self, party_name: str) -> list[str]:
        return [
            self.name,
            f"Type: {self.unit_type}",
            f"Party: {party_name}",
            *self.stats.display_lines(),
            *self.equipment.display_lines(),
            f"DMG ({self.attack_mode_label()}): {self.projected_attack_damage()}",
            f"ACC: {self.attack_accuracy()}%  Flee: {self.flee_rating()}%",
            f"RNG: {self.attack_range_label}",
            f"DEF: {self.effective_defense()}",
        ]

    def perform_move(self, col: int, row: int, units: list, grid: Grid) -> str:
        if not self.can_move_to(col, row, units, grid):
            raise ValueError(f"{self.name} cannot move to ({col}, {row}).")

        self.col = col
        self.row = row
        message = f"{self.name} moves to ({col}, {row})."
        print(message)
        return message

    def can_attack(self, target) -> bool:
        return target.is_alive() and target.party_id != self.party_id

    def modify_outgoing_damage(self, target, base_damage: int) -> int:
        return base_damage

    def modify_incoming_damage(self, attacker, damage: int) -> int:
        return max(1, damage - self.effective_defense())

    def calculate_damage(self, target) -> int:
        base = max(1, self.projected_attack_damage())
        return max(1, self.modify_outgoing_damage(target, base))

    def apply_damage(self, amount: int) -> None:
        self.hp = max(0, self.hp - amount)

    def get_attack_flavor(self, target) -> str:
        weapon = self.equipment.weapon_for_attack()
        if weapon:
            return f"{self.name} attacks with {weapon.name}!"
        return f"{self.name} attacks unarmed!"

    def receive_hit(self, damage: int, attacker) -> int:
        final_damage = max(1, self.modify_incoming_damage(attacker, damage))
        self.apply_damage(final_damage)
        message = f"{self.name} takes {final_damage} damage from {attacker.name}."
        print(message)
        return final_damage

    def perform_attack(self, target) -> tuple[int, str]:
        if not self.can_attack(target):
            raise ValueError(f"{self.name} cannot attack {target.name}.")

        chance = self.hit_chance_against(target)
        if not roll_hits(chance):
            message = f"{self.name} missed {target.name}! ({chance}% hit)"
            print(message)
            return 0, f"{self.name} missed {target.name}!"

        damage = self.calculate_damage(target)
        actual_damage = target.receive_hit(damage, self)
        hit_message = f"{self.name} hits {target.name} for {actual_damage} DMG."
        print(hit_message)

        flavor = self.get_attack_flavor(target)
        print(flavor)
        return actual_damage, flavor

    def perform_interact(self, col: int, row: int, units: list) -> str:
        message = self.get_interact_dialog(col, row, units)
        print(message)
        return message
