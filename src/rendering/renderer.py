"""Pygame drawing helpers."""

from collections.abc import Callable

import pygame

from src import settings
from src.entities.party import Party
from src.rendering.buttons import Button
from src.rendering.panels import HoverTooltip, TileInfoPanel, TurnQueuePanel
from src.systems.actor.turn import TurnManager
from src.systems.env.grid import Grid
from src.units.base import Unit


class Renderer:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.font = pygame.font.SysFont(None, 22)
        self.hud_font = pygame.font.SysFont(None, 24)
        self.small_font = pygame.font.SysFont(None, 20)
        self.turn_queue_panel = TurnQueuePanel()
        self.tile_info_panel = TileInfoPanel()
        self.hover_tooltip = HoverTooltip()

    def clear(self) -> None:
        self.screen.fill(settings.COLOR_BACKGROUND)

    def draw_grid(self, grid: Grid) -> None:
        for col in range(grid.cols):
            for row in range(grid.rows):
                x, y = grid.tile_to_pixel(col, row)
                rect = pygame.Rect(x, y, grid.tile_size, grid.tile_size)
                pygame.draw.rect(self.screen, settings.COLOR_GRID_LINE, rect, 1)

    def draw_tile_fill(
        self,
        grid: Grid,
        col: int,
        row: int,
        color: tuple[int, int, int],
    ) -> None:
        x, y = grid.tile_to_pixel(col, row)
        rect = pygame.Rect(x + 1, y + 1, grid.tile_size - 2, grid.tile_size - 2)
        pygame.draw.rect(self.screen, color, rect)

    def draw_units(
        self,
        grid: Grid,
        units: list[Unit],
        parties: list[Party],
        current_actor: Unit | None,
    ) -> None:
        party_colors = {party.id: party.color for party in parties}

        for unit in units:
            if not unit.is_alive():
                continue

            x, y = grid.tile_to_pixel(unit.col, unit.row)
            center = (x + grid.tile_size // 2, y + grid.tile_size // 2)
            radius = grid.tile_size // 3
            color = party_colors.get(unit.party_id, settings.COLOR_TEXT)

            if unit is current_actor:
                pygame.draw.circle(
                    self.screen,
                    settings.COLOR_ACTIVE_ACTOR,
                    center,
                    radius + 6,
                    3,
                )

            pygame.draw.circle(self.screen, color, center, radius)
            pygame.draw.circle(self.screen, settings.COLOR_TEXT, center, radius, 2)

            label = self.font.render(unit.name[0].upper(), True, settings.COLOR_TEXT)
            self.screen.blit(label, label.get_rect(center=center))

    def draw_hud(
        self,
        status_message: str,
        turn_info: str,
        buttons: list[Button],
        sub_buttons: list[Button] | None = None,
    ) -> None:
        panel = pygame.Rect(0, settings.GRID_HEIGHT, settings.SCREEN_WIDTH, settings.HUD_HEIGHT)
        pygame.draw.rect(self.screen, (20, 20, 28), panel)
        pygame.draw.line(
            self.screen,
            settings.COLOR_GRID_LINE,
            (0, settings.GRID_HEIGHT),
            (settings.SCREEN_WIDTH, settings.GRID_HEIGHT),
            2,
        )

        turn_text = self.hud_font.render(turn_info, True, settings.COLOR_TEXT)
        self.screen.blit(turn_text, (settings.BUTTON_MARGIN, panel.y + 10))

        status = self.small_font.render(status_message, True, (170, 190, 210))
        self.screen.blit(status, (settings.BUTTON_MARGIN, panel.y + 38))

        if sub_buttons:
            for button in sub_buttons:
                button.draw(self.screen, self.small_font)

        for button in buttons:
            button.draw(self.screen, self.small_font)

    def draw_sidebar(
        self,
        turn_manager: TurnManager,
        parties: list[Party],
        party_name_for: Callable[[int], str],
        inspected_lines: list[str] | None,
    ) -> None:
        self.turn_queue_panel.draw(self.screen, turn_manager, parties, party_name_for)
        if inspected_lines:
            self.tile_info_panel.draw(self.screen, inspected_lines)

    def draw_hover_tooltip(
        self,
        mouse_pos: tuple[int, int],
        lines: list[str],
    ) -> None:
        self.hover_tooltip.draw(self.screen, mouse_pos, lines)
