"""Knight template — behavior only. Stats and gear come from data."""

from src.units.base import Unit


class Knight(Unit):
    UNIT_TYPE = "knight"
    DEFAULT_RACE = "human"

    def modify_outgoing_damage(self, target, base_damage: int) -> int:
        damage = super().modify_outgoing_damage(target, base_damage)
        if target.unit_type == "grunt":
            return damage + 1
        return damage

    def get_attack_flavor(self, target) -> str:
        weapon = self.equipment.weapon_for_attack()
        if weapon and weapon.item_type == "lance":
            return f"sluushh! {self.name} thrusts a lance at {target.name}!"
        if weapon:
            return f"sluushh! {self.name} strikes with {weapon.name}!"
        return f"sluushh! {self.name} lunges unarmed at {target.name}!"
