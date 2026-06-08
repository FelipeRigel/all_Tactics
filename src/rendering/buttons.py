"""Simple clickable UI buttons."""

from dataclasses import dataclass

import pygame

from src import settings


@dataclass
class Button:
    label: str
    rect: pygame.Rect
    enabled: bool = True
    active: bool = False
    payload: int | None = None

    def contains(self, pos: tuple[int, int]) -> bool:
        return self.enabled and self.rect.collidepoint(pos)

    def draw(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        if not self.enabled:
            fill = (45, 45, 55)
            border = (70, 70, 80)
            text_color = (120, 120, 130)
        elif self.active:
            fill = settings.COLOR_SELECTED
            border = settings.COLOR_TEXT
            text_color = (20, 20, 30)
        else:
            fill = (55, 65, 90)
            border = settings.COLOR_GRID_HIGHLIGHT
            text_color = settings.COLOR_TEXT

        pygame.draw.rect(screen, fill, self.rect, border_radius=6)
        pygame.draw.rect(screen, border, self.rect, 2, border_radius=6)
        text = font.render(self.label, True, text_color)
        screen.blit(text, text.get_rect(center=self.rect.center))
