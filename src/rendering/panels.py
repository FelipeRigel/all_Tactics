"""Sidebar and tooltip panels."""

from collections.abc import Callable

import pygame

from src import settings
from src.entities.party import Party
from src.systems.actor.turn import TurnManager
from src.units.base import Unit


def unit_stat_lines(unit: Unit, party_name: str) -> list[str]:
    return unit.stat_lines(party_name)


def tile_stat_lines(col: int, row: int, unit: Unit | None, party_name: str | None) -> list[str]:
    if unit:
        lines = unit_stat_lines(unit, party_name or f"Party {unit.party_id}")
        return [*lines, f"Pos: ({col}, {row})"]
    return [f"Tile ({col}, {row})", "Empty"]


class TurnQueuePanel:
    def draw(
        self,
        screen: pygame.Surface,
        turn_manager: TurnManager,
        parties: list[Party],
        party_name_for: Callable[[int], str],
    ) -> None:
        panel = pygame.Rect(settings.SIDEBAR_X, 0, settings.SIDEBAR_WIDTH, settings.GRID_HEIGHT)
        pygame.draw.rect(screen, (22, 24, 34), panel)
        pygame.draw.line(
            screen,
            settings.COLOR_GRID_LINE,
            (settings.SIDEBAR_X, 0),
            (settings.SIDEBAR_X, settings.GRID_HEIGHT),
            2,
        )

        title_font = pygame.font.SysFont(None, 26)
        row_font = pygame.font.SysFont(None, 22)
        small_font = pygame.font.SysFont(None, 20)

        x = settings.SIDEBAR_X + 14
        y = 16

        title = title_font.render("Turn Queue", True, settings.COLOR_TEXT)
        screen.blit(title, (x, y))
        y += 32

        round_text = small_font.render(
            f"Round {turn_manager.round_number}",
            True,
            (170, 190, 210),
        )
        screen.blit(round_text, (x, y))
        y += 28

        ordered = turn_manager.ordered_queue()
        if not ordered:
            empty = row_font.render("No units", True, (140, 140, 150))
            screen.blit(empty, (x, y))
            return

        party_colors = {party.id: party.color for party in parties}
        current = turn_manager.current_actor

        for index, unit in enumerate(ordered):
            is_current = unit is current
            prefix = ">" if is_current else " "
            party = party_name_for(unit.party_id)
            line = f"{prefix} {unit.name} ({party[0]})"
            color = settings.COLOR_ACTIVE_ACTOR if is_current else settings.COLOR_TEXT
            text = row_font.render(line, True, color)
            screen.blit(text, (x, y))

            dot_x = settings.SIDEBAR_X + settings.SIDEBAR_WIDTH - 28
            dot_y = y + 8
            pygame.draw.circle(
                screen,
                party_colors.get(unit.party_id, settings.COLOR_TEXT),
                (dot_x, dot_y),
                6,
            )

            spd = small_font.render(f"SPD {unit.speed}", True, (130, 150, 170))
            screen.blit(spd, (x + 12, y + 20))
            y += 44


class TileInfoPanel:
    def draw(
        self,
        screen: pygame.Surface,
        lines: list[str],
        title: str = "Tile Info",
    ) -> None:
        panel = pygame.Rect(
            settings.SIDEBAR_X,
            settings.GRID_HEIGHT - 200,
            settings.SIDEBAR_WIDTH,
            200,
        )
        pygame.draw.rect(screen, (18, 20, 30), panel)
        pygame.draw.line(
            screen,
            settings.COLOR_GRID_LINE,
            (settings.SIDEBAR_X, panel.y),
            (settings.SCREEN_WIDTH, panel.y),
            2,
        )

        title_font = pygame.font.SysFont(None, 24)
        line_font = pygame.font.SysFont(None, 21)

        x = settings.SIDEBAR_X + 14
        y = panel.y + 12

        header = title_font.render(title, True, settings.COLOR_TEXT)
        screen.blit(header, (x, y))
        y += 30

        for line in lines:
            text = line_font.render(line, True, (180, 195, 215))
            screen.blit(text, (x, y))
            y += 22


class HoverTooltip:
    def draw(
        self,
        screen: pygame.Surface,
        mouse_pos: tuple[int, int],
        lines: list[str],
    ) -> None:
        if not lines:
            return

        font = pygame.font.SysFont(None, 21)
        padding = 10
        line_height = 22
        width = max(font.size(line)[0] for line in lines) + padding * 2
        height = len(lines) * line_height + padding * 2

        x = mouse_pos[0] + 16
        y = mouse_pos[1] + 16

        if x + width > settings.SIDEBAR_X - 8:
            x = mouse_pos[0] - width - 16
        if y + height > settings.GRID_HEIGHT - 8:
            y = mouse_pos[1] - height - 16

        rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(screen, (12, 14, 22), rect, border_radius=6)
        pygame.draw.rect(screen, settings.COLOR_GRID_HIGHLIGHT, rect, 2, border_radius=6)

        text_y = y + padding
        for line in lines:
            text = font.render(line, True, settings.COLOR_TEXT)
            screen.blit(text, (x + padding, text_y))
            text_y += line_height
