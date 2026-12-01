"""Gestor de escenas con una escena activa y transición por fundido."""

from __future__ import annotations

from enum import Enum, auto

import pygame

from scenes.scene import Scene, SceneAction, SceneName
from ui import theme

EPSILON = 1e-6
MAX_PASOS = 4


class _Phase(Enum):
    NONE = auto()
    OUT = auto()
    IN = auto()


class SceneManager:
    """Mantiene la escena activa y aplica los cambios con fundido."""

    def __init__(
        self,
        scenes: dict[SceneName, Scene],
        initial: SceneName,
        size: tuple[int, int],
    ) -> None:
        self._scenes = dict(scenes)
        self._current_name = initial
        self._active = self._scenes[initial]
        self._phase = _Phase.NONE
        self._target: SceneName | None = None
        self._out_time = 0.0
        self._in_time = 0.0
        self._half = theme.TRANSITION_HALF_SECONDS
        self._veil = pygame.Surface(size, pygame.SRCALPHA)
        self._active.on_enter()

    @property
    def current_scene(self) -> SceneName:
        return self._current_name

    @property
    def in_transition(self) -> bool:
        return self._phase is not _Phase.NONE

    def change_scene(self, target: SceneName) -> None:
        """Solicita un cambio de escena si no hay otro en curso."""
        if target == self._current_name or self._phase is not _Phase.NONE:
            return
        if target not in self._scenes:
            raise KeyError(f"Escena no registrada: {target}")

        self._target = target
        self._phase = _Phase.OUT
        self._out_time = 0.0
        self._in_time = 0.0

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Procesa un evento; devuelve False cuando debe cerrarse la aplicación."""
        if event.type == pygame.QUIT:
            return False
        if self._phase is not _Phase.NONE:
            return True

        command = self._active.handle_event(event)
        if command is None:
            return True
        if command.action is SceneAction.QUIT:
            return False
        if command.target is not None:
            self.change_scene(command.target)
        return True

    def update(self, dt: float) -> None:
        """Actualiza la escena y consume el tiempo de la transición."""
        if dt < 0.0:
            dt = 0.0

        if self._phase is _Phase.NONE:
            self._active.update(dt)
            return

        # La escena activa sigue animándose durante el fundido.
        self._active.update(dt)

        restante = dt
        pasos = 0
        while (
            self._phase is not _Phase.NONE
            and restante > 0.0
            and pasos < MAX_PASOS
        ):
            pasos += 1

            if self._phase is _Phase.OUT:
                disponible = max(0.0, self._half - self._out_time)
                paso = min(restante, disponible)
                self._out_time += paso
                restante -= paso

                if disponible <= 0.0 or self._out_time >= self._half - EPSILON:
                    self._active.on_exit()
                    if self._target is None:
                        self._phase = _Phase.NONE
                        return
                    self._current_name = self._target
                    self._active = self._scenes[self._target]
                    self._active.on_enter()
                    self._phase = _Phase.IN

            if self._phase is _Phase.IN:
                disponible = max(0.0, self._half - self._in_time)
                paso = min(restante, disponible)
                self._in_time += paso
                restante -= paso

                if disponible <= 0.0 or self._in_time >= self._half - EPSILON:
                    self._phase = _Phase.NONE
                    self._target = None
                    if restante > 0.0:
                        self._active.update(restante)
                    restante = 0.0

    def draw(self, surface: pygame.Surface) -> None:
        """Dibuja la escena activa y, si procede, la capa de fundido."""
        self._active.draw(surface)

        if self._phase is _Phase.NONE:
            return

        mitad = max(self._half, EPSILON)
        if self._phase is _Phase.OUT:
            progreso = self._out_time / mitad
        else:
            progreso = 1.0 - self._in_time / mitad

        alfa = round(255 * min(1.0, max(0.0, progreso)))
        self._veil.fill((0, 0, 0, alfa))
        surface.blit(self._veil, (0, 0))
