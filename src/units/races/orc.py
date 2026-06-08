"""Orc — tough and strong, slower and heavier."""

from src.units.races.base import RaceProfile

ORC = RaceProfile(
    race_id="orc",
    display_name="Orc",
    base_hp=30,
    base_mp=10,
    strength=11,
    intelligence=6,
    wisdom=7,
    constitution=13,
    dexterity=8,
    spd=5,
    weight=16,
    mv=2,
)
