"""Battle parties (2–5 teams supported)."""

from dataclasses import dataclass

from src import settings


@dataclass(frozen=True)
class Party:
    id: int
    name: str

    @property
    def color(self) -> tuple[int, int, int]:
        return settings.PARTY_COLORS[self.id % len(settings.PARTY_COLORS)]


def build_parties(count: int) -> list[Party]:
    if not 2 <= count <= 5:
        raise ValueError("Party count must be between 2 and 5.")

    default_names = ["Azure", "Crimson", "Verdant", "Golden", "Violet"]
    return [Party(id=i, name=default_names[i]) for i in range(count)]
