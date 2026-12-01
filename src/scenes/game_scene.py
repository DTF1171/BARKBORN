"""Escena jugable: orquesta mundo, entrada, HUD y estados."""

from __future__ import annotations

import pygame

from scenes.scene import Scene, SceneCommand, SceneName
from systems.input_state import InputState
from ui.hud import HUD
from world.game_world import GameWorld, WorldState

KINDS = ("apolo", "luna")


class GameScene(Scene):
    """Conecta el teclado con la simulación y dibuja la interfaz."""

    def __init__(self) -> None:
        self._world = GameWorld()
        self._hud = HUD()
        self._jump_pending = False
        self._ability_pending = False
        self._select_index = 0

    def on_enter(self) -> None:
        self._world.reset()
        self._hud.reset()
        self._jump_pending = False
        self._ability_pending = False
        self._select_index = 0

    def handle_event(self, event: pygame.event.Event) -> SceneCommand | None:
        if event.type != pygame.KEYDOWN:
            return None

        if event.key == pygame.K_ESCAPE:
            return SceneCommand.change(SceneName.MAIN_MENU)

        state = self._world.state
        if state is WorldState.SELECT:
            if event.key in (pygame.K_LEFT, pygame.K_a):
                self._select_index = 0
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self._select_index = 1
            elif event.key in (pygame.K_1, pygame.K_KP1):
                self._start("apolo")
            elif event.key in (pygame.K_2, pygame.K_KP2):
                self._start("luna")
            elif event.key in (
                pygame.K_RETURN,
                pygame.K_KP_ENTER,
                pygame.K_SPACE,
            ):
                self._start(KINDS[self._select_index])
        elif state is WorldState.PLAYING:
            if event.key == pygame.K_SPACE:
                self._jump_pending = True
            elif event.key == pygame.K_e:
                self._ability_pending = True
        elif event.key == pygame.K_r:
            self._world.restart()
            self._jump_pending = False
            self._ability_pending = False

        return None

    def _start(self, kind: str) -> None:
        self._world.start(kind)
        self._jump_pending = False
        self._ability_pending = False

    def update(
        self, dt: float, intent: InputState | None = None
    ) -> None:
        if intent is None:
            intent = InputState(
                move_axis=self._read_axis(),
                jump_pressed=self._jump_pending,
                shoot=self._read_shoot(),
                ability_pressed=self._ability_pending,
            )
            self._jump_pending = False
            self._ability_pending = False

        self._world.update(dt, intent)

    @staticmethod
    def _read_axis() -> float:
        keys = pygame.key.get_pressed()
        izquierda = keys[pygame.K_a] or keys[pygame.K_LEFT]
        derecha = keys[pygame.K_d] or keys[pygame.K_RIGHT]
        return (1.0 if derecha else 0.0) - (1.0 if izquierda else 0.0)

    @staticmethod
    def _read_shoot() -> bool:
        return bool(pygame.key.get_pressed()[pygame.K_j])

    def draw(self, surface: pygame.Surface) -> None:
        self._world.draw(surface)
        state = self._world.state
        if state is WorldState.SELECT:
            self._hud.draw_companion_select(surface, self._select_index)
            return

        self._hud.draw(surface, self._world)
        if state is WorldState.DEAD:
            self._hud.draw_message(
                surface, "DERROTADA", (236, 96, 86)
            )
        elif state is WorldState.CLEARED:
            self._hud.draw_message(
                surface, "ZONA DESPEJADA", (126, 220, 126)
            )
