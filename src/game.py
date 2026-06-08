"""Main game loop and state orchestration."""

import pygame

from src import settings
from src.level.loader import build_scene
from src.rendering.buttons import Button
from src.rendering.renderer import Renderer
from src.scene.scene import Scene
from src.systems.actor.action import ActionMode
from src.systems.actor.turn import TurnManager
from src.systems.env.battlefield import unit_at
from src.units.base import Unit


class Game:
    def __init__(self) -> None:
        pygame.init()
        self.scene = build_scene("demo")
        self._apply_scene_dimensions()

        self.screen = pygame.display.set_mode(
            (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)
        )
        pygame.display.set_caption(f"{settings.TITLE} — {self.scene.level_name}")
        self.clock = pygame.time.Clock()
        self.running = True

        self.turn_manager = TurnManager(self.scene.actors)
        self.turn_manager.begin_actor_turn()
        self.renderer = Renderer(self.screen)

        self.action_mode = ActionMode.NONE
        self.attack_menu_open = False
        self.attack_choice_buttons: list[Button] = []
        self.highlight_tiles: set[tuple[int, int]] = set()
        self.highlight_units: list[Unit] = []
        self.status_message = ""
        self.buttons = self._create_buttons()
        self.hover_tile: tuple[int, int] | None = None
        self.inspected_tile: tuple[int, int] | None = None
        self.mouse_pos = (0, 0)

        self._begin_actor_turn_ui()

    def _apply_scene_dimensions(self) -> None:
        settings.GRID_COLS = self.scene.map_data.cols
        settings.GRID_ROWS = self.scene.map_data.rows
        settings.GRID_WIDTH = settings.GRID_COLS * settings.TILE_SIZE
        settings.GRID_HEIGHT = settings.GRID_ROWS * settings.TILE_SIZE
        settings.SIDEBAR_X = settings.GRID_WIDTH
        settings.SCREEN_WIDTH = settings.GRID_WIDTH + settings.SIDEBAR_WIDTH
        settings.SCREEN_HEIGHT = settings.GRID_HEIGHT + settings.HUD_HEIGHT

    def _main_button_y(self) -> int:
        return settings.GRID_HEIGHT + 106

    def _sub_button_y(self) -> int:
        return settings.GRID_HEIGHT + 70

    def _create_buttons(self) -> list[Button]:
        labels = ["Move", "Attack", "Interact", "Wait"]
        buttons: list[Button] = []
        x = settings.BUTTON_MARGIN

        for label in labels:
            rect = pygame.Rect(x, self._main_button_y(), settings.BUTTON_WIDTH, settings.BUTTON_HEIGHT)
            buttons.append(Button(label=label, rect=rect))
            x += settings.BUTTON_WIDTH + settings.BUTTON_GAP

        return buttons

    def _current_actor(self) -> Unit | None:
        return self.turn_manager.current_actor

    def _default_status_message(self) -> str:
        actor = self._current_actor()
        if actor is None:
            return "No units remain."
        party = self.scene.party_name(actor.party_id)
        return (
            f"{party} {actor.name}'s turn. "
            "Use Move / Attack / Interact once each, or Wait to end early."
        )

    def _turn_info(self) -> str:
        actor = self._current_actor()
        if actor is None:
            return f"Round {self.turn_manager.round_number} | Battle over"

        party = self.scene.party_name(actor.party_id)
        moved = "done" if self.turn_manager.has_moved else "ready"
        acted = "done" if self.turn_manager.has_acted else "ready"
        return (
            f"Round {self.turn_manager.round_number} | "
            f"{party} {actor.name} ({actor.unit_type}, SPD {actor.speed}) | "
            f"Move: {moved} | Act: {acted}"
        )

    def _sync_buttons(self) -> None:
        move_btn, attack_btn, interact_btn, wait_btn = self.buttons
        actor_alive = self._current_actor() is not None

        move_btn.enabled = actor_alive and self.turn_manager.can_move()
        attack_btn.enabled = actor_alive and self.turn_manager.can_act()
        interact_btn.enabled = actor_alive and self.turn_manager.can_act()
        wait_btn.enabled = actor_alive

        move_btn.active = self.action_mode == ActionMode.MOVE
        attack_btn.active = self.attack_menu_open or self.action_mode == ActionMode.ATTACK
        interact_btn.active = self.action_mode == ActionMode.INTERACT

    def _clear_action_mode(self) -> None:
        actor = self._current_actor()
        if actor:
            actor.equipment.clear_attack_choice()

        self.action_mode = ActionMode.NONE
        self.attack_menu_open = False
        self.attack_choice_buttons = []
        self.highlight_tiles = set()
        self.highlight_units = []

    def _begin_actor_turn_ui(self) -> None:
        self._clear_action_mode()
        self.status_message = self._default_status_message()

        if self.turn_manager.can_move():
            self._set_action_mode(ActionMode.MOVE)

    def _set_action_mode(self, mode: ActionMode) -> None:
        actor = self._current_actor()
        if actor is None:
            return

        self.attack_menu_open = False
        self.attack_choice_buttons = []
        grid = self.scene.grid

        if mode == ActionMode.MOVE:
            if not self.turn_manager.can_move():
                return
            self.action_mode = ActionMode.MOVE
            self.highlight_tiles = actor.get_move_targets(self.scene.actors, grid)
            self.highlight_units = []
            self.status_message = "Move: click a green tile."

        elif mode == ActionMode.ATTACK:
            if not self.turn_manager.can_act():
                return
            self._open_attack_menu()
            return

        elif mode == ActionMode.INTERACT:
            if not self.turn_manager.can_act():
                return
            self.action_mode = ActionMode.INTERACT
            self.highlight_tiles = actor.get_interact_targets(self.scene.actors, grid)
            self.highlight_units = []
            self.status_message = "Interact: click an adjacent tile or unit."

    def _open_attack_menu(self) -> None:
        actor = self._current_actor()
        if actor is None:
            return

        self.action_mode = ActionMode.NONE
        self.attack_menu_open = True
        self.highlight_tiles = set()
        self.highlight_units = []

        choices: list[tuple[str, int | None]] = [("Unarmed", None)]
        for slot_index, weapon in actor.equipment.equipped_weapons():
            choices.append((weapon.name, slot_index))

        self.attack_choice_buttons = []
        x = settings.BUTTON_MARGIN
        for label, weapon_index in choices:
            rect = pygame.Rect(
                x,
                self._sub_button_y(),
                settings.SUB_BUTTON_WIDTH,
                settings.SUB_BUTTON_HEIGHT,
            )
            self.attack_choice_buttons.append(
                Button(label=label, rect=rect, payload=weapon_index)
            )
            x += settings.SUB_BUTTON_WIDTH + 6

        self.status_message = "Attack: choose Unarmed or a weapon."

    def _select_attack_choice(self, weapon_index: int | None) -> None:
        actor = self._current_actor()
        if actor is None:
            return

        actor.equipment.set_attack_choice(weapon_index)
        self.attack_menu_open = False
        self.attack_choice_buttons = []
        self.action_mode = ActionMode.ATTACK

        self.highlight_units = actor.get_attack_targets(self.scene.actors)
        self.highlight_tiles = {unit.position for unit in self.highlight_units}

        mode_label = actor.attack_mode_label()
        if self.highlight_units:
            self.status_message = f"{mode_label} attack: click a highlighted enemy."
        else:
            self.status_message = f"No enemies in range for {mode_label} attack."

    def _handle_wait(self) -> None:
        actor = self._current_actor()
        if actor is None:
            return

        self._clear_action_mode()
        self.status_message = f"{actor.name} waits."
        self._advance_turn()

    def _advance_turn(self) -> None:
        self.turn_manager.end_turn()

        if self._current_actor() is None:
            self._clear_action_mode()
            self.status_message = "Battle over."
            return

        self._begin_actor_turn_ui()

    def _is_on_grid(self, pos: tuple[int, int]) -> bool:
        return pos[0] < settings.GRID_WIDTH and pos[1] < settings.GRID_HEIGHT

    def _inspect_tile(self, col: int, row: int) -> None:
        self.inspected_tile = (col, row)
        unit = unit_at(self.scene.actors, col, row)
        if unit:
            self.status_message = f"Inspecting {unit.name} ({unit.unit_type})."
        else:
            self.status_message = f"Inspecting tile ({col}, {row})."

    def _try_select_move_on_actor_click(self, col: int, row: int) -> bool:
        actor = self._current_actor()
        if actor is None:
            return False

        clicked = unit_at(self.scene.actors, col, row)
        if clicked is not actor:
            return False

        if self.turn_manager.can_move():
            self._set_action_mode(ActionMode.MOVE)
            return True

        return False

    def _handle_board_click(self, pos: tuple[int, int]) -> None:
        actor = self._current_actor()
        if actor is None:
            return

        tile = self.scene.grid.pixel_to_tile(*pos)
        if tile is None:
            return

        col, row = tile

        if self.action_mode == ActionMode.MOVE:
            if tile not in self.highlight_tiles:
                return

            self.status_message = actor.perform_move(
                col, row, self.scene.actors, self.scene.grid
            )
            self.turn_manager.mark_moved()
            self._clear_action_mode()
            return

        if self.action_mode == ActionMode.ATTACK:
            target = unit_at(self.scene.actors, col, row)
            if target is None or target not in self.highlight_units:
                return

            damage, attack_dialog = actor.perform_attack(target)
            self.turn_manager.mark_acted()
            self._clear_action_mode()
            if damage == 0:
                self.status_message = attack_dialog
            elif target.is_alive():
                self.status_message = (
                    f"{attack_dialog} ({damage} DMG — "
                    f"{target.hp}/{target.max_hp} HP)"
                )
            else:
                self.status_message = f"{attack_dialog} {target.name} defeated!"
                self.turn_manager.rebuild_queue()
            return

        if self.action_mode == ActionMode.INTERACT:
            clicked_unit = unit_at(self.scene.actors, col, row)
            if tile not in self.highlight_tiles and clicked_unit is None:
                return
            if clicked_unit is actor:
                return

            self.status_message = actor.perform_interact(col, row, self.scene.actors)
            self.turn_manager.mark_acted()
            self._clear_action_mode()

    def _handle_click(self, pos: tuple[int, int]) -> None:
        if self.attack_menu_open:
            for button in self.attack_choice_buttons:
                if button.contains(pos):
                    self._select_attack_choice(button.payload)
                    return

        for index, button in enumerate(self.buttons):
            if not button.contains(pos):
                continue

            if index == 0:
                self._set_action_mode(ActionMode.MOVE)
            elif index == 1:
                self._set_action_mode(ActionMode.ATTACK)
            elif index == 2:
                self._set_action_mode(ActionMode.INTERACT)
            elif index == 3:
                self._handle_wait()
            return

        if self.action_mode != ActionMode.NONE:
            self._handle_board_click(pos)
            return

        if self._is_on_grid(pos):
            tile = self.scene.grid.pixel_to_tile(*pos)
            if tile and self._try_select_move_on_actor_click(*tile):
                return
            if tile:
                self._inspect_tile(*tile)

    def _update_hover_tile(self, pos: tuple[int, int]) -> None:
        self.mouse_pos = pos
        if not self._is_on_grid(pos):
            self.hover_tile = None
            return

        tile = self.scene.grid.pixel_to_tile(*pos)
        self.hover_tile = tile

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEMOTION:
                self._update_hover_tile(event.pos)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._handle_click(event.pos)

    def draw(self) -> None:
        self._sync_buttons()
        self.renderer.clear()
        self.renderer.draw_grid(self.scene.grid)

        color_by_mode = {
            ActionMode.MOVE: settings.COLOR_MOVE_RANGE,
            ActionMode.ATTACK: settings.COLOR_ATTACK_RANGE,
            ActionMode.INTERACT: settings.COLOR_INTERACT_RANGE,
        }
        if self.action_mode in color_by_mode:
            for col, row in self.highlight_tiles:
                self.renderer.draw_tile_fill(
                    self.scene.grid, col, row, color_by_mode[self.action_mode]
                )

        actor = self._current_actor()
        if actor:
            col, row = actor.position
            self.renderer.draw_tile_fill(
                self.scene.grid, col, row, settings.COLOR_SELECTED
            )

        self.renderer.draw_units(
            self.scene.grid,
            self.scene.actors,
            self.scene.parties,
            actor,
        )

        inspected_lines = None
        if self.inspected_tile:
            inspected_lines = self.scene.tile_info_at(*self.inspected_tile)
        self.renderer.draw_sidebar(
            self.turn_manager,
            self.scene.parties,
            self.scene.party_name,
            inspected_lines,
        )

        if self.hover_tile:
            hover_lines = self.scene.tile_info_at(*self.hover_tile)
            self.renderer.draw_hover_tooltip(self.mouse_pos, hover_lines)

        sub_buttons = self.attack_choice_buttons if self.attack_menu_open else None
        self.renderer.draw_hud(
            self.status_message,
            self._turn_info(),
            self.buttons,
            sub_buttons,
        )
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            self.handle_events()
            self.draw()
            self.clock.tick(settings.FPS)

        pygame.quit()
