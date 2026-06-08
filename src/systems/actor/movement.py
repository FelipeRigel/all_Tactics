"""Movement range and tile reachability."""

from collections import deque

from src.systems.env.grid import Grid


def get_reachable_tiles(actor, units: list, grid: Grid) -> set[tuple[int, int]]:
    """Return empty tiles the actor can reach within move_range."""
    start = actor.position
    occupied = {
        (other.col, other.row)
        for other in units
        if other.is_alive() and other is not actor
    }
    reachable: set[tuple[int, int]] = set()
    queue: deque[tuple[int, int, int]] = deque([(start[0], start[1], 0)])
    visited = {start}

    while queue:
        col, row, distance = queue.popleft()
        if distance > 0:
            reachable.add((col, row))

        if distance >= actor.move_range:
            continue

        for ncol, nrow in grid.neighbors(col, row):
            if (ncol, nrow) in visited or (ncol, nrow) in occupied:
                continue
            visited.add((ncol, nrow))
            queue.append((ncol, nrow, distance + 1))

    return reachable
