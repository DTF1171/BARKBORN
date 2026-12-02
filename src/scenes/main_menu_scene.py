"""Menú principal ilustrado con botones de madera y navegación por teclado/ratón."""

from __future__ import annotations

import pygame

from scenes.scene import SESSION, Scene, SceneCommand, SceneName
from ui import theme
from ui.assets import load_screen_background
from ui.components import Button, Panel, paw_icon
from ui.text import render_text

OPCIONES = ["JUGAR", "NIVELES", "PUNTAJES", "AYUDA", "CRÉDITOS", "SALIR"]
GOLD_TEXT = (255, 214, 122)

PANEL_RECT = pygame.Rect(508, 100, 280, 322)
BUTTON_RECT = pygame.Rect(526, 150, 244, 34)
BUTTON_GAP = 42


class MainMenuScene(Scene):
    """Pantalla de inicio con la portada oficial y botones reales de Pygame."""

    def __init__(self) -> None:
        self._background = load_screen_background("main_menu", theme.WINDOW_SIZE)
        self._font_menu = pygame.font.Font(None, theme.FONT_MENU_SIZE)
        self._font_small = pygame.font.Font(None, theme.FONT_SMALL_SIZE)
        self._font_header = pygame.font.Font(None, 19)

        self._panel = Panel(PANEL_RECT, fill=(8, 16, 22, 214), radius=18)
        self._buttons = [
            Button(
                opcion,
                (BUTTON_RECT.x, BUTTON_RECT.y + i * BUTTON_GAP, BUTTON_RECT.w, BUTTON_RECT.h),
                self._font_menu,
            )
            for i, opcion in enumerate(OPCIONES)
        ]
        self._index = 0
        self._time = 0.0

        self._header = render_text(
            self._font_header, "MENÚ PRINCIPAL", GOLD_TEXT
        )
        self._footer = render_text(
            self._font_small,
            "W/S o FLECHAS  NAVEGAR     ENTER  ELEGIR     RATÓN  CLIC",
            (236, 240, 240),
        )
        self._footer_rect = self._footer.get_rect(
            center=(theme.WINDOW_WIDTH // 2, theme.WINDOW_HEIGHT - 18)
        )
        self._footer_bar = pygame.Surface(
            (self._footer.get_width() + 30, 26), pygame.SRCALPHA
        )
        self._footer_bar.fill((6, 12, 16, 190))
        self._paw = paw_icon(16, (255, 222, 128))
        self._sync_selection()

    # ------------------------------------------------------------------
    # Ciclo de escena
    # ------------------------------------------------------------------
    def on_enter(self) -> None:
        self._index = 0
        self._sync_selection()
        for boton in self._buttons:
            boton.reset_hover()

    def handle_event(self, event: pygame.event.Event) -> SceneCommand | None:
        if event.type == pygame.MOUSEMOTION:
            self._update_hover(event.pos)
            return None
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for indice, boton in enumerate(self._buttons):
                if boton.hit(event.pos):
                    self._index = indice
                    self._sync_selection()
                    return self._activate()
            return None
        if event.type != pygame.KEYDOWN:
            return None

        if event.key in (pygame.K_UP, pygame.K_w):
            self._move(-1)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self._move(1)
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            return self._activate()
        return None

    def _update_hover(self, pos: tuple[int, int]) -> None:
        for indice, boton in enumerate(self._buttons):
            if boton.set_hover(pos):
                self._index = indice
                self._sync_selection()

    def _move(self, delta: int) -> None:
        self._index = (self._index + delta) % len(self._buttons)
        self._sync_selection()

    def _sync_selection(self) -> None:
        for indice, boton in enumerate(self._buttons):
            boton.selected = indice == self._index

    def _activate(self) -> SceneCommand:
        opcion = self._buttons[self._index].label
        if opcion == "JUGAR":
            SESSION.start_level = 0
            return SceneCommand.change(SceneName.GAME)
        if opcion == "NIVELES":
            return SceneCommand.change(SceneName.LEVEL_SELECT)
        if opcion == "PUNTAJES":
            return SceneCommand.change(SceneName.SCORES)
        if opcion == "AYUDA":
            return SceneCommand.change(SceneName.HELP)
        if opcion == "CRÉDITOS":
            return SceneCommand.change(SceneName.CREDITS)
        return SceneCommand.quit()

    def update(self, dt: float) -> None:
        self._time += max(0.0, dt)
        for boton in self._buttons:
            boton.update(dt)

    # ------------------------------------------------------------------
    # Dibujo
    # ------------------------------------------------------------------
    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self._background.surface, (0, 0))

        self._panel.draw(surface)
        surface.blit(
            self._paw,
            self._paw.get_rect(center=(PANEL_RECT.x + 26, PANEL_RECT.y + 25)),
        )
        surface.blit(self._header, (PANEL_RECT.x + 42, PANEL_RECT.y + 16))

        for boton in self._buttons:
            boton.draw(surface, self._time)

        surface.blit(
            self._footer_bar,
            self._footer_bar.get_rect(center=self._footer_rect.center),
        )
        surface.blit(self._footer, self._footer_rect)

        if not self._background.available:
            aviso = render_text(self._font_small, self._background.aviso, (255, 224, 150))
            surface.blit(aviso, (16, theme.WINDOW_HEIGHT - 22))
