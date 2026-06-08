"""Playable races and default stat baselines."""

from src.units.races.base import RaceProfile, compute_max_hp, compute_mp
from src.units.races.human import HUMAN
from src.units.races.orc import ORC
from src.units.races.registry import RACES, get_race

__all__ = [
    "HUMAN",
    "ORC",
    "RACES",
    "RaceProfile",
    "compute_max_hp",
    "compute_mp",
    "get_race",
]
