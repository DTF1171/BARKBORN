"""Pantalla de título: portada a pantalla completa y olas animadas."""

from __future__ import annotations

import pygame

from scenes.scene import Scene, SceneCommand, SceneName
from ui import theme
from ui.text import draw_text_centered
from ui.title_background import TitleBackground


class TitleScene(Scene):
    """Muestra la portada y espera una pulsación para ir al menú."""

    def __init__(self) -> None:
        self._background = TitleBackground(theme.WINDOW_SIZE)
        self._font = pygame.font.Font(None, 24)

    def handle_event(self, event: pygame.event.Event) -> SceneCommand | None:
        if event.type == pygame.KEYDOWN:
            return SceneCommand.change(SceneName.MAIN_MENU)
        return None

    def update(self, dt: float) -> None:
        self._background.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        if self._background.disponible:
            self._background.draw(surface)
        else:
            surface.fill(theme.FALLBACK_COLOR)
            draw_text_centered(
                surface,
                self._font,
                "No se encontró la portada",
                (theme.WINDOW_WIDTH // 2, 200),
                theme.WARNING_COLOR,
            )
            draw_text_centered(
                surface,
                self._font,
                "Pulsa cualquier tecla para continuar",
                (theme.WINDOW_WIDTH // 2, 232),
                theme.TEXT_MUTED,
            )
