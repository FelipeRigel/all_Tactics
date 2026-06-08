"""Battlefield queries and tile occupancy."""


def unit_at(units: list, col: int, row: int):
    for unit in units:
        if unit.is_alive() and unit.col == col and unit.row == row:
            return unit
    return None
