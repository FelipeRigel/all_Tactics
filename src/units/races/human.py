"""Human — balanced, agile baseline."""

from src.units.races.base import RaceProfile

HUMAN = RaceProfile(
    race_id="human",
    display_name="Human",
    base_hp=20,
    base_mp=20,
    strength=10,
    intelligence=10,
    wisdom=10,
    constitution=10,
    dexterity=10,
    spd=7,
    weight=12,
    mv=3,
)
