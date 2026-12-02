"""Interfaz común de escenas, comandos y estado de sesión."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum, auto

import pygame


class SceneName(Enum):
    """Identificadores de las escenas registradas."""

    TITLE = auto()
    MAIN_MENU = auto()
    HELP = auto()
    CREDITS = auto()
    LEVEL_SELECT = auto()
    SCORES = auto()
    GAME = auto()


class SceneAction(Enum):
    """Acciones que una escena puede solicitar al gestor."""

    CHANGE = auto()
    QUIT = auto()


@dataclass(frozen=True)
class SceneCommand:
    """Orden devuelta por una escena al gestor."""

    action: SceneAction
    target: SceneName | None = None

    @classmethod
    def change(cls, target: SceneName) -> "SceneCommand":
        return cls(SceneAction.CHANGE, target)

    @classmethod
    def quit(cls) -> "SceneCommand":
        return cls(SceneAction.QUIT)


class Session:
    """Estado compartido entre menús y partida (nivel elegido, récords)."""

    def __init__(self) -> None:
        self.start_level = 0
        self.last_score = 0
        self.last_time = 0.0
        self.last_outcome = ""
        self.best_score = 0


SESSION = Session()


class Scene(ABC):
    """Contrato mínimo que implementa cada escena."""

    def on_enter(self) -> None:
        """Se llama al entrar en la escena."""

    def on_exit(self) -> None:
        """Se llama al salir de la escena."""

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> SceneCommand | None:
        """Procesa un evento y devuelve un comando o None."""

    @abstractmethod
    def update(self, dt: float) -> None:
        """Actualiza el estado de la escena."""

    @abstractmethod
    def draw(self, surface: pygame.Surface) -> None:
        """Dibuja la escena sobre la superficie indicada."""
