"""Equipment slots attached to each actor."""

from dataclasses import dataclass, field

from src.equipment.base import (
    BOOSTER_SLOT_COUNT,
    WEAPON_SLOT_COUNT,
    Accessory,
    Armor,
    Booster,
    Boots,
    Gloves,
    Helmet,
    Ring,
    Weapon,
)


@dataclass
class EquipmentSlots:
    """
    Full actor loadout.

    Weapons: 3 slots — pick one per attack action.
    Boosters: 4 slots — reserved for future magic items.
    """

    weapons: list[Weapon | None] = field(
        default_factory=lambda: [None] * WEAPON_SLOT_COUNT
    )
    armor: Armor | None = None
    helmet: Helmet | None = None
    boots: Boots | None = None
    accessory: Accessory | None = None
    left_ring: Ring | None = None
    right_ring: Ring | None = None
    gloves: Gloves | None = None
    boosters: list[Booster | None] = field(
        default_factory=lambda: [None] * BOOSTER_SLOT_COUNT
    )

    # Per-turn attack selection: None = unarmed, 0-2 = weapon slot index
    attack_weapon_index: int | None = None

    def equip_weapon(self, item: Weapon, slot: int = 0) -> None:
        if not 0 <= slot < WEAPON_SLOT_COUNT:
            raise ValueError(f"Weapon slot must be 0-{WEAPON_SLOT_COUNT - 1}.")
        self.weapons[slot] = item

    def equip_armor(self, item: Armor) -> None:
        self.armor = item

    def set_attack_choice(self, weapon_index: int | None) -> None:
        if weapon_index is not None and not self.weapons[weapon_index]:
            raise ValueError(f"No weapon in slot {weapon_index}.")
        self.attack_weapon_index = weapon_index

    def clear_attack_choice(self) -> None:
        self.attack_weapon_index = None

    def weapon_for_attack(self) -> Weapon | None:
        if self.attack_weapon_index is None:
            return None
        return self.weapons[self.attack_weapon_index]

    def equipped_weapons(self) -> list[tuple[int, Weapon]]:
        return [(i, weapon) for i, weapon in enumerate(self.weapons) if weapon]

    def attack_bonus(self) -> int:
        weapon = self.weapon_for_attack()
        return weapon.attack_bonus() if weapon else 0

    def defense_bonus(self) -> int:
        total = 0
        for piece in (
            self.armor,
            self.helmet,
            self.boots,
            self.accessory,
            self.left_ring,
            self.right_ring,
            self.gloves,
        ):
            if piece:
                total += piece.defense_bonus()
        for booster in self.boosters:
            if booster:
                total += booster.defense_bonus()
        return total

    def attack_range_bounds(self) -> tuple[int, int] | None:
        weapon = self.weapon_for_attack()
        if weapon:
            return weapon.min_range, weapon.max_range
        return None

    def weight_bonus(self) -> int:
        total = 0
        for weapon in self.weapons:
            if weapon:
                total += weapon.weight_bonus()
        for piece in (
            self.armor,
            self.helmet,
            self.boots,
            self.accessory,
            self.left_ring,
            self.right_ring,
            self.gloves,
        ):
            if piece:
                total += piece.weight_bonus()
        for booster in self.boosters:
            if booster:
                total += booster.weight_bonus()
        return total

    def display_lines(self) -> list[str]:
        lines = ["--- Equipment ---"]
        for index, weapon in enumerate(self.weapons):
            if weapon:
                lines.append(
                    f"W{index + 1}: {weapon.name} "
                    f"(DMG {weapon.weapon_damage()}, {weapon.attack_kind}, "
                    f"RNG {weapon.range_label()})"
                )
            else:
                lines.append(f"W{index + 1}: Empty")

        slot_labels = [
            ("Armor", self.armor),
            ("Helmet", self.helmet),
            ("Boots", self.boots),
            ("Accessory", self.accessory),
            ("L.Ring", self.left_ring),
            ("R.Ring", self.right_ring),
            ("Gloves", self.gloves),
        ]
        for label, piece in slot_labels:
            if piece:
                lines.append(f"{label}: {piece.name} (DEF+{piece.defense_bonus()})")
            else:
                lines.append(f"{label}: Empty")

        for index, booster in enumerate(self.boosters):
            if booster:
                lines.append(f"Booster {index + 1}: {booster.name}")
            else:
                lines.append(f"Booster {index + 1}: Empty")

        return lines
