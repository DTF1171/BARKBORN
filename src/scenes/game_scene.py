"""Escena de juego provisional, sin gameplay."""

from __future__ import annotations

import pygame

from scenes.scene import Scene, SceneCommand, SceneName
from ui import theme
from ui.text import draw_text_centered


class GameScene(Scene):
    """Placeholder que recuerda que aún no hay gameplay."""

    def __init__(self) -> None:
        self._font_title = pygame.font.Font(None, 48)
        self._font_body = pygame.font.Font(None, 24)
        self._font_footer = pygame.font.Font(None, 18)

    def handle_event(self, event: pygame.event.Event) -> SceneCommand | None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return SceneCommand.change(SceneName.MAIN_MENU)
        return None

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        draw_text_centered(
            surface,
            self._font_title,
            "JUEGO",
            (theme.WINDOW_WIDTH // 2, 150),
            theme.ACCENT_COLOR,
        )
        draw_text_centered(
            surface,
            self._font_body,
            "ESCENA PROVISIONAL",
            (theme.WINDOW_WIDTH // 2, 220),
        )
        draw_text_centered(
            surface,
            self._font_body,
            "Todavía no hay personajes, movimiento, física ni combate.",
            (theme.WINDOW_WIDTH // 2, 256),
        )
        draw_text_centered(
            surface,
            self._font_footer,
            "ESC: VOLVER AL MENÚ",
            (theme.WINDOW_WIDTH // 2, 410),
            theme.TEXT_MUTED,
        )
