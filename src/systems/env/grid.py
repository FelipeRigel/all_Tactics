"""Battlefield grid and tile logic."""

from src import settings


class Grid:
    def __init__(self, cols: int, rows: int) -> None:
        self.cols = cols
        self.rows = rows
        self.tile_size = settings.TILE_SIZE

    def is_in_bounds(self, col: int, row: int) -> bool:
        return 0 <= col < self.cols and 0 <= row < self.rows

    def pixel_to_tile(self, x: int, y: int) -> tuple[int, int] | None:
        col = x // self.tile_size
        row = y // self.tile_size
        if self.is_in_bounds(col, row):
            return col, row
        return None

    def tile_to_pixel(self, col: int, row: int) -> tuple[int, int]:
        return col * self.tile_size, row * self.tile_size

    def neighbors(self, col: int, row: int) -> list[tuple[int, int]]:
        candidates = [(col + 1, row), (col - 1, row), (col, row + 1), (col, row - 1)]
        return [pos for pos in candidates if self.is_in_bounds(*pos)]
