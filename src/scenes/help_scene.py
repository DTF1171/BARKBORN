"""Pantalla provisional de ayuda."""

from __future__ import annotations

import pygame

from scenes.scene import Scene, SceneCommand, SceneName
from ui import theme
from ui.text import draw_text_centered

LINEAS = (
    "Navega el menú con las flechas o W/S.",
    "Pulsa Enter o Espacio para seleccionar.",
    "Escape vuelve al menú principal.",
    "",
    "Contenido provisional.",
)


class HelpScene(Scene):
    """Muestra instrucciones básicas de navegación."""

    def __init__(self) -> None:
        self._font_title = pygame.font.Font(None, 40)
        self._font_body = pygame.font.Font(None, 22)
        self._font_footer = pygame.font.Font(None, 18)

    def handle_event(self, event: pygame.event.Event) -> SceneCommand | None:
        if event.type == pygame.KEYDOWN and event.key in (
            pygame.K_ESCAPE,
            pygame.K_RETURN,
            pygame.K_KP_ENTER,
            pygame.K_SPACE,
        ):
            return SceneCommand.change(SceneName.MAIN_MENU)
        return None

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        draw_text_centered(
            surface,
            self._font_title,
            "AYUDA",
            (theme.WINDOW_WIDTH // 2, 90),
            theme.ACCENT_COLOR,
        )
        for indice, linea in enumerate(LINEAS):
            if linea:
                draw_text_centered(
                    surface,
                    self._font_body,
                    linea,
                    (theme.WINDOW_WIDTH // 2, 170 + indice * 34),
                )
        draw_text_centered(
            surface,
            self._font_footer,
            "ESC: VOLVER AL MENÚ",
            (theme.WINDOW_WIDTH // 2, 410),
            theme.TEXT_MUTED,
        )
