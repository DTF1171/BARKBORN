"""Menú principal sobre la portada, con animación localizada del mar."""

from __future__ import annotations

import pygame

from scenes.scene import Scene, SceneCommand, SceneName
from ui import theme
from ui.menu import Menu
from ui.text import draw_text, render_text
from ui.title_background import TitleBackground

OPCIONES = ["JUGAR", "AYUDA", "CRÉDITOS", "SALIR"]
LINE_HEIGHT = 34


class MainMenuScene(Scene):
    """Pantalla de inicio: portada, olas y opciones del menú."""

    def __init__(self) -> None:
        self._background = TitleBackground(theme.WINDOW_SIZE, blur=True)
        self._menu = Menu(OPCIONES)

        self._font_title = pygame.font.Font(None, theme.FONT_TITLE_SIZE)
        self._font_menu = pygame.font.Font(None, theme.FONT_MENU_SIZE)
        self._font_small = pygame.font.Font(None, theme.FONT_SMALL_SIZE)

        self._menu.prepare(self._font_menu)
        self._panel = pygame.Surface(theme.PANEL_RECT.size, pygame.SRCALPHA)
        self._panel.fill(theme.PANEL_COLOR)
        self._title = render_text(
            self._font_title, "BARKBORN", theme.ACCENT_COLOR
        )
        self._veil = pygame.Surface(theme.WINDOW_SIZE, pygame.SRCALPHA)
        self._veil.fill(theme.MENU_VEIL_COLOR)
        self._help = render_text(
            self._font_small,
            "FLECHAS/W-S: MOVER     ENTER: SELECCIONAR",
            theme.TEXT_MUTED,
        )
        self._help_rect = self._help.get_rect(
            center=(theme.WINDOW_WIDTH // 2, theme.WINDOW_HEIGHT - 24)
        )

    def on_enter(self) -> None:
        self._menu.reset()

    def handle_event(self, event: pygame.event.Event) -> SceneCommand | None:
        if event.type != pygame.KEYDOWN:
            return None

        if event.key in (pygame.K_UP, pygame.K_w):
            self._menu.move(-1)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self._menu.move(1)
        elif event.key in (
            pygame.K_RETURN,
            pygame.K_KP_ENTER,
            pygame.K_SPACE,
        ):
            return self._activate()
        return None

    def _activate(self) -> SceneCommand:
        opcion = self._menu.selected_item
        if opcion == "JUGAR":
            return SceneCommand.change(SceneName.GAME)
        if opcion == "AYUDA":
            return SceneCommand.change(SceneName.HELP)
        if opcion == "CRÉDITOS":
            return SceneCommand.change(SceneName.CREDITS)
        return SceneCommand.quit()

    def update(self, dt: float) -> None:
        self._background.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        if self._background.disponible:
            self._background.draw(surface)
            surface.blit(self._veil, (0, 0))
        else:
            surface.fill(theme.FALLBACK_COLOR)

        surface.blit(self._panel, theme.PANEL_RECT.topleft)
        surface.blit(
            self._title,
            (theme.PANEL_RECT.x + 14, theme.PANEL_RECT.y + 8),
        )
        self._menu.draw(
            surface,
            (theme.PANEL_RECT.x + 12, theme.PANEL_RECT.y + 54),
            LINE_HEIGHT,
        )
        surface.blit(self._help, self._help_rect)

        if not self._background.disponible:
            draw_text(
                surface,
                self._font_small,
                self._background.aviso,
                (24, 240),
                theme.WARNING_COLOR,
            )
