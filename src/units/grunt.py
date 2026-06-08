"""Grunt template — behavior only. Stats and gear come from data."""

from src.units.base import Unit


class Grunt(Unit):
    UNIT_TYPE = "grunt"
    DEFAULT_RACE = "orc"

    def modify_incoming_damage(self, attacker, damage: int) -> int:
        reduced = super().modify_incoming_damage(attacker, damage) - 1
        return max(1, reduced)

    def get_attack_flavor(self, target) -> str:
        weapon = self.equipment.weapon_for_attack()
        if weapon and weapon.item_type == "bow":
            return f"twang! {self.name} looses an arrow at {target.name}!"
        if weapon:
            return f"Bunk! {self.name} slams with {weapon.name}!"
        return f"Bunk! {self.name} smashes unarmed toward {target.name}!"
